"""
Celery Configuration and Task Definitions
"""

import logging
import os
from celery import Celery
from datetime import datetime
from backend.models import db, Analysis

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(__name__)

# Configure Celery from environment
celery_app.conf.update(
    broker_url=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    result_backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes hard limit
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
)


@celery_app.task(bind=True, max_retries=3)
def run_analysis(self, analysis_id: str):
    """
    Run website analysis asynchronously

    Args:
        analysis_id: Analysis record ID
    """
    from backend.app import create_app
    from backend.services.analyzer import WebsiteAnalyzer

    app = create_app()

    try:
        with app.app_context():
            # Get analysis record
            analysis = Analysis.query.filter_by(id=analysis_id).first()
            if not analysis:
                logger.error(f'Analysis {analysis_id} not found')
                return {'error': 'Analysis not found'}

            # Update status
            analysis.status = 'processing'
            analysis.progress = 10
            db.session.commit()

            logger.info(f'Starting analysis for {analysis.url}')

            # Run analysis
            analyzer = WebsiteAnalyzer()
            try:
                results = analyzer.analyze_complete(analysis.url)

                # Update progress
                analysis.progress = 75

                if results.get('success'):
                    # Store results
                    analysis.seo_analysis = results.get('seo')
                    analysis.performance_analysis = results.get('performance')
                    analysis.technology_analysis = results.get('technology')
                    analysis.keywords_analysis = results.get('keywords')
                    analysis.content_analysis = results.get('content')
                    analysis.status = 'completed'
                    analysis.progress = 100
                    analysis.completed_at = datetime.utcnow()

                    logger.info(f'Analysis completed: {analysis_id}')
                else:
                    analysis.status = 'failed'
                    analysis.error_message = results.get('error', 'Unknown error')
                    analysis.progress = 100

                    logger.error(f'Analysis failed: {analysis_id} - {results.get("error")}')

                db.session.commit()
                return {'status': analysis.status, 'id': analysis_id}

            finally:
                analyzer.close()

    except self.MaxRetriesExceededError:
        logger.error(f'Max retries exceeded for analysis {analysis_id}')
        with app.app_context():
            analysis = Analysis.query.filter_by(id=analysis_id).first()
            if analysis:
                analysis.status = 'failed'
                analysis.error_message = 'Task failed after multiple retries'
                analysis.progress = 100
                db.session.commit()

    except Exception as exc:
        logger.error(f'Task error for {analysis_id}: {exc}', exc_info=True)

        # Retry with exponential backoff
        retry_in = 2 ** self.request.retries
        raise self.retry(exc=exc, countdown=retry_in)


@celery_app.task
def cleanup_old_analyses():
    """
    Cleanup old analysis records
    This task can be scheduled with Celery Beat
    """
    from backend.app import create_app
    from datetime import timedelta

    app = create_app()

    with app.app_context():
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        deleted_count = Analysis.query.filter(
            Analysis.created_at < cutoff_date
        ).delete()
        db.session.commit()

        logger.info(f'Deleted {deleted_count} old analyses')
        return {'deleted': deleted_count}


@celery_app.task
def send_analysis_report(analysis_id: str, email: str):
    """
    Send analysis report via email
    Not implemented yet
    """
    logger.info(f'Sending report for analysis {analysis_id} to {email}')
    # TODO: Implement email sending
    return {'sent': True, 'analysis_id': analysis_id, 'email': email}

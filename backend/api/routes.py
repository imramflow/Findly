import threading
from flask import Blueprint, request, jsonify
from flask_babel import gettext as _
import uuid
import logging
from backend.models import db, Analysis
from backend.utils.validators import validate_url
from backend.celery_app import run_analysis
from datetime import datetime

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api')


def _run_analysis_inline(analysis_id):
    """Run analysis in background thread when Celery is unavailable"""
    from backend.app import create_app
    from backend.services.analyzer import WebsiteAnalyzer

    app = create_app()
    with app.app_context():
        analysis = Analysis.query.filter_by(id=analysis_id).first()
        if not analysis:
            logger.error(f'Inline analysis {analysis_id} not found')
            return

        analysis.status = 'processing'
        analysis.progress = 10
        db.session.commit()
        logger.info(f'Starting inline analysis for {analysis.url}')

        analyzer = WebsiteAnalyzer()
        try:
            results = analyzer.analyze_complete(analysis.url)
            analysis.progress = 75

            if results.get('success'):
                analysis.seo_analysis = results.get('seo')
                analysis.performance_analysis = results.get('performance')
                analysis.technology_analysis = results.get('technology')
                analysis.keywords_analysis = results.get('keywords')
                analysis.content_analysis = results.get('content')
                analysis.status = 'completed'
                analysis.progress = 100
                analysis.completed_at = datetime.utcnow()
                logger.info(f'Inline analysis completed: {analysis_id}')
            else:
                analysis.status = 'failed'
                analysis.error_message = results.get('error', 'Unknown error')
                analysis.progress = 100
                logger.error(f'Inline analysis failed: {analysis_id} - {results.get("error")}')

            db.session.commit()
        finally:
            analyzer.close()


@api_bp.route('/analyze', methods=['POST'])
def start_analysis():
    """Start a new competitor analysis"""
    data = request.get_json()

    if not data or 'url' not in data:
        return jsonify({'error': _('URL is required')}), 400

    url = data.get('url', '').strip()
    language = data.get('language', 'en')
    include_backlinks = data.get('include_backlinks', False)

    # Validate URL
    if not validate_url(url):
        return jsonify({'error': _('Invalid URL format')}), 400

    # Create analysis record
    analysis_id = str(uuid.uuid4())
    analysis = Analysis(
        id=analysis_id,
        url=url,
        language=language,
        include_backlinks=include_backlinks,
        status='queued'
    )

    try:
        db.session.add(analysis)
        db.session.commit()
        logger.info(f'Analysis created: {analysis_id} for URL: {url}')

        # Try Celery first; fall back to inline thread if unavailable
        celery_queued = False
        try:
            run_analysis.delay(analysis_id)
            celery_queued = True
            logger.debug(f'Analysis task queued to Celery: {analysis_id}')
        except Exception as e:
            logger.warning(f'Celery unavailable ({e}), running analysis inline')

        if not celery_queued:
            thread = threading.Thread(target=_run_analysis_inline, args=(analysis_id,), daemon=True)
            thread.start()

        return jsonify({
            'jobId': analysis_id,
            'status': 'queued',
            'url': url,
            'message': _('Analysis queued successfully')
        }), 202

    except Exception as e:
        db.session.rollback()
        logger.error(f'Error creating analysis: {e}')
        return jsonify({'error': _('Failed to create analysis')}), 500


@api_bp.route('/analysis/<job_id>', methods=['GET'])
def get_analysis(job_id):
    """Get analysis status and results"""
    try:
        analysis = Analysis.query.filter_by(id=job_id).first()

        if not analysis:
            return jsonify({'error': _('Analysis not found')}), 404

        return jsonify(analysis.to_dict()), 200

    except Exception as e:
        logger.error(f'Error fetching analysis: {e}')
        return jsonify({'error': _('Failed to fetch analysis')}), 500


@api_bp.route('/analyses', methods=['GET'])
def list_analyses():
    """List all analyses with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        # Limit per_page to 100
        per_page = min(per_page, 100)

        query = Analysis.query.order_by(Analysis.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page)

        return jsonify({
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'analyses': [a.to_dict() for a in pagination.items]
        }), 200

    except Exception as e:
        logger.error(f'Error listing analyses: {e}')
        return jsonify({'error': _('Failed to fetch analyses')}), 500


@api_bp.route('/analysis/<job_id>', methods=['DELETE'])
def delete_analysis(job_id):
    """Delete an analysis"""
    try:
        analysis = Analysis.query.filter_by(id=job_id).first()

        if not analysis:
            return jsonify({'error': _('Analysis not found')}), 404

        db.session.delete(analysis)
        db.session.commit()
        logger.info(f'Analysis deleted: {job_id}')

        return jsonify({'message': _('Analysis deleted successfully')}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f'Error deleting analysis: {e}')
        return jsonify({'error': _('Failed to delete analysis')}), 500


@api_bp.route('/analysis/<job_id>/report', methods=['GET'])
def get_report(job_id):
    """Generate and download PDF report"""
    try:
        from backend.generators.pdf_report import PDFReportGenerator
        from flask import send_file

        analysis = Analysis.query.filter_by(id=job_id).first()

        if not analysis:
            return jsonify({'error': _('Analysis not found')}), 404

        if analysis.status != 'completed':
            return jsonify({
                'error': _('Analysis not completed yet'),
                'status': analysis.status
            }), 400

        # Compile analysis data
        analysis_data = {
            'url': analysis.url,
            'seo': analysis.seo_analysis,
            'performance': analysis.performance_analysis,
            'technology': analysis.technology_analysis,
            'keywords': analysis.keywords_analysis,
            'content': analysis.content_analysis,
        }

        # Generate PDF
        generator = PDFReportGenerator()
        pdf_buffer = generator.generate(analysis_data)

        # Return PDF file
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'analysis_{job_id}.pdf'
        )

    except Exception as e:
        logger.error(f'Error generating report: {e}')
        return jsonify({'error': _('Failed to generate report')}), 500


@api_bp.route('/status', methods=['GET'])
def app_status():
    """Get application status and configuration"""
    return jsonify({
        'status': 'running',
        'version': '0.1.0',
        'languages': ['en', 'fr', 'ar'],
        'features': {
            'seo_analysis': True,
            'performance_analysis': True,
            'technology_detection': True,
            'keyword_extraction': True,
            'content_analysis': True,
            'pdf_reports': False,  # Not implemented yet
        }
    }), 200

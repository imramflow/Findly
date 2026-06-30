import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { motion, AnimatePresence } from 'framer-motion';
import AnalysisForm from '../components/AnalysisForm';
import RecentAnalyses from '../components/RecentAnalyses';
import ResultsView from '../components/ResultsView';
import ScanAnimation from '../components/ScanAnimation';
import { analysisAPI, pollAnalysisStatus } from '../services/api';

function Home({ onAnalysisStart, recentAnalyses }) {
  const { t } = useTranslation();
  const [error, setError] = useState('');
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [scanProgress, setScanProgress] = useState(0);
  const [scanStatus, setScanStatus] = useState('idle');
  const [scanStep, setScanStep] = useState('');

  const handleAnalysisSubmit = async (url, language) => {
    setError('');
    setIsAnalyzing(true);
    setScanProgress(0);
    setScanStatus('processing');
    setScanStep('seo');

    try {
      const startResult = await analysisAPI.startAnalysis(url, language);

      if (!startResult.success) {
        setError(startResult.error);
        setIsAnalyzing(false);
        setScanStatus('idle');
        return;
      }

      const jobId = startResult.data.jobId;

      const analysis = {
        jobId,
        url,
        status: 'queued',
        progress: 0,
        createdAt: new Date().toISOString(),
        seo: null,
        performance: null,
        technology: null,
        content: null,
      };

      setCurrentAnalysis(analysis);
      onAnalysisStart(analysis);

      // Simulate scan progress steps
      const progressInterval = setInterval(() => {
        setScanProgress((prev) => {
          const next = prev + Math.random() * 8 + 2;
          if (next > 95) {
            clearInterval(progressInterval);
            return 95;
          }
          if (next > 20 && next < 30) setScanStep('performance');
          else if (next > 45 && next < 55) setScanStep('technology');
          else if (next > 70 && next < 80) setScanStep('content');
          return Math.min(next, 95);
        });
      }, 800);

      try {
        const completedAnalysis = await pollAnalysisStatus(jobId, 2000);
        clearInterval(progressInterval);
        setScanProgress(100);
        setScanStatus('completed');
        setTimeout(() => {
          setIsAnalyzing(false);
          setScanStatus('idle');
          setCurrentAnalysis(completedAnalysis);
        }, 800);
      } catch (pollError) {
        clearInterval(progressInterval);
        setScanStatus('failed');
        setError(pollError.message || t('errors.failedToAnalyze'));
        setTimeout(() => {
          setIsAnalyzing(false);
          setScanStatus('idle');
          setCurrentAnalysis({
            ...analysis,
            status: 'failed',
            error_message: pollError.message,
          });
        }, 1500);
      }
    } catch (err) {
      setError(err.message || t('errors.networkError'));
      setScanStatus('failed');
      setTimeout(() => {
        setIsAnalyzing(false);
        setScanStatus('idle');
      }, 1500);
    }
  };

  const handleDownloadPDF = async () => {
    if (!currentAnalysis?.jobId) return;

    try {
      const result = await analysisAPI.getReport(currentAnalysis.jobId);
      if (result.success) {
        const url = window.URL.createObjectURL(new Blob([result.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `${currentAnalysis.jobId}.pdf`);
        document.body.appendChild(link);
        link.click();
        link.parentChild.removeChild(link);
      } else {
        setError(result.error || t('errors.failedToGenerateReport'));
      }
    } catch (err) {
      setError(err.message || t('errors.failedToGenerateReport'));
    }
  };

  const features = [
    { icon: '📊', title: t('seo.title'), desc: 'Analyze page title, meta description, headings, keywords, and mobile optimization' },
    { icon: '⚡', title: t('performance.title'), desc: 'Measure page size, image optimization, and estimate Core Web Vitals' },
    { icon: '🔧', title: t('technology.title'), desc: 'Detect CMS, frameworks, libraries, analytics tools, and CDN services' },
    { icon: '📝', title: t('content.title'), desc: 'Evaluate word count, readability, sentiment, and content uniqueness' },
    { icon: '💡', title: t('results.title'), desc: 'Get AI-powered recommendations to improve your competitive position' },
    { icon: '📄', title: t('report.title'), desc: 'Download professional PDF reports with all analysis results' },
  ];

  return (
    <div className="home-page relative">
      {/* Scan Animation Overlay */}
      <AnimatePresence>
        {(isAnalyzing || scanStatus === 'completed' || scanStatus === 'failed') && (
          <ScanAnimation
            progress={scanProgress}
            status={scanStatus}
            currentStep={scanStep}
          />
        )}
      </AnimatePresence>

      <div className="max-w-6xl mx-auto relative z-10">
        {/* Results after completion */}
        {currentAnalysis && !isAnalyzing && currentAnalysis.status === 'completed' && (
          <motion.div
            className="mb-12"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <ResultsView
              analysis={currentAnalysis}
              loading={false}
              error={null}
              onDownloadPDF={handleDownloadPDF}
            />
            <div className="mt-8 text-center">
              <motion.button
                onClick={() => setCurrentAnalysis(null)}
                className="btn btn-secondary"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                {t('common.back')}
              </motion.button>
            </div>
          </motion.div>
        )}

        {/* Show Form if No Active Analysis */}
        {(!currentAnalysis || (currentAnalysis.status === 'completed' && !isAnalyzing)) && (
          <>
            {/* Hero Section */}
            <motion.section
              className="text-center mb-16 pt-8"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              <motion.h2
                className="text-5xl md:text-7xl font-bold mb-6 gradient-text"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.1 }}
              >
                {t('common.appTitle')}
              </motion.h2>
              <motion.p
                className="text-lg text-white/50 max-w-2xl mx-auto leading-relaxed"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3 }}
              >
                Analyze any competitor and get detailed insights about their SEO, performance,
                technology stack, and content strategy.
              </motion.p>
            </motion.section>

            {/* Analysis Form */}
            <motion.section
              className="mb-16 max-w-lg mx-auto"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <AnalysisForm onSubmit={handleAnalysisSubmit} />
              {error && (
                <motion.div
                  className="alert alert-error mt-4"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  {error}
                </motion.div>
              )}
            </motion.section>
          </>
        )}

        {/* Features Section */}
        <motion.section
          className="mb-16"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true, margin: '-100px' }}
        >
          <motion.h3
            className="text-2xl md:text-3xl font-bold text-white mb-10 text-center"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            What We Analyze
          </motion.h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {features.map((feature, idx) => (
              <motion.div
                key={idx}
                className="glass rounded-xl p-6 glass-hover"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.05 * idx, duration: 0.4 }}
                whileHover={{ y: -4 }}
              >
                <div className="text-3xl mb-4">{feature.icon}</div>
                <h4 className="text-lg font-semibold text-white mb-2">{feature.title}</h4>
                <p className="text-sm text-white/50 leading-relaxed">{feature.desc}</p>
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* Recent Analyses */}
        {recentAnalyses && recentAnalyses.length > 0 && (
          <motion.section
            className="mb-16"
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
          >
            <h3 className="text-2xl font-bold text-white mb-6">{t('history.title')}</h3>
            <RecentAnalyses analyses={recentAnalyses} />
          </motion.section>
        )}

        {/* Benefits Section */}
        <motion.section
          className="glass rounded-2xl p-8 md:p-10 mb-16"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true, margin: '-50px' }}
        >
          <h3 className="text-2xl md:text-3xl font-bold text-white mb-8">
            Why Use {t('common.appName')}?
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              { title: 'Comprehensive Analysis', desc: 'Get insights across 5 different analysis types' },
              { title: 'AI-Powered', desc: 'Smart algorithms analyze competitor strategies' },
              { title: 'Actionable Insights', desc: 'Get specific recommendations to improve your site' },
              { title: 'Professional Reports', desc: 'Download PDF reports for presentations' },
              { title: 'Multi-Language', desc: 'Available in English, French, and Arabic' },
              { title: 'Mobile-Friendly', desc: 'Works seamlessly on any device' },
            ].map((benefit, idx) => (
              <motion.div
                key={idx}
                className="flex items-start gap-3 p-4 rounded-lg bg-white/5"
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.05 * idx }}
              >
                <div className="w-6 h-6 rounded-full bg-gradient-to-br from-green-400 to-emerald-500 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                </div>
                <div>
                  <p className="font-medium text-white">{benefit.title}</p>
                  <p className="text-sm text-white/50">{benefit.desc}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.section>
      </div>
    </div>
  );
}

export default Home;

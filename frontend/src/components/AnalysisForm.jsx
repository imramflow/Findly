import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { motion } from 'framer-motion';

function AnalysisForm({ onSubmit }) {
  const { t } = useTranslation();
  const [url, setUrl] = useState('');
  const [language, setLanguage] = useState('en');
  const [includeBacklinks, setIncludeBacklinks] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [shake, setShake] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!url.trim()) {
      setShake(true);
      setTimeout(() => setShake(false), 500);
      setError(t('errors.urlRequired'));
      return;
    }

    let finalUrl = url.trim();
    if (!finalUrl.startsWith('http://') && !finalUrl.startsWith('https://')) {
      finalUrl = 'https://' + finalUrl;
    }

    try {
      new URL(finalUrl);
    } catch {
      setShake(true);
      setTimeout(() => setShake(false), 500);
      setError(t('errors.urlInvalid'));
      return;
    }

    setLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: finalUrl, language, include_backlinks: includeBacklinks }),
      });

      if (!response.ok) throw new Error(t('errors.failedToAnalyze'));

      await response.json();
      onSubmit(finalUrl, language);
      setUrl('');
      setIncludeBacklinks(false);
    } catch (err) {
      setError(err.message || t('errors.networkError'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      className="glass rounded-2xl p-8"
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-400 to-indigo-500 flex items-center justify-center text-white text-lg shadow-lg shadow-blue-500/20">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
          </svg>
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">{t('form.submit')}</h2>
          <p className="text-sm text-white/50">Enter a URL to analyze</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="form-group">
          <label className="block text-sm font-medium text-white/70 mb-2">{t('form.url')}</label>
          <div className="relative">
            <div className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30">
              <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
              </svg>
            </div>
            <motion.input
              type="text"
              placeholder={t('form.urlPlaceholder')}
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              disabled={loading}
              className="input-field w-full pl-10"
              animate={shake ? { x: [0, -8, 8, -6, 6, 0] } : {}}
              transition={{ duration: 0.4 }}
            />
          </div>
          {error && !error.includes('Network') && (
            <motion.p
              className="mt-2 text-sm text-red-400"
              initial={{ opacity: 0, y: -4 }}
              animate={{ opacity: 1, y: 0 }}
            >
              {error}
            </motion.p>
          )}
        </div>

        <div className="form-group">
          <label className="block text-sm font-medium text-white/70 mb-2">{t('form.language')}</label>
          <select value={language} onChange={(e) => setLanguage(e.target.value)} disabled={loading} className="input-field w-full">
            <option value="en">English</option>
            <option value="fr">Français</option>
            <option value="ar">العربية</option>
          </select>
        </div>

        <div className="form-group">
          <label className="flex items-center gap-3 cursor-pointer group">
            <div className="relative">
              <input
                type="checkbox"
                checked={includeBacklinks}
                onChange={(e) => setIncludeBacklinks(e.target.checked)}
                disabled={loading}
                className="sr-only"
              />
              <div className={`w-5 h-5 rounded-md border transition-all duration-200 flex items-center justify-center ${
                includeBacklinks
                  ? 'bg-blue-500 border-blue-500 shadow-lg shadow-blue-500/20'
                  : 'border-white/20 group-hover:border-white/40'
              }`}>
                {includeBacklinks && (
                  <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                )}
              </div>
            </div>
            <span className="text-sm text-white/60 group-hover:text-white/80 transition-colors">
              {t('form.includeBacklinks')}
            </span>
          </label>
        </div>

        {error && (
          <motion.div
            className="alert alert-error"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
          >
            {error}
          </motion.div>
        )}

        <motion.button
          type="submit"
          disabled={loading || !url}
          className="w-full btn btn-primary text-base py-3 relative overflow-hidden"
          whileHover={!loading && url ? { scale: 1.01 } : {}}
          whileTap={!loading && url ? { scale: 0.98 } : {}}
        >
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <motion.div
                className="w-5 h-5 border-2 border-white rounded-full border-t-transparent"
                animate={{ rotate: 360 }}
                transition={{ duration: 0.6, repeat: Infinity, ease: 'linear' }}
              />
              {t('form.processing')}
            </span>
          ) : (
            <>
              <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
              </svg>
              {t('form.submit')}
            </>
          )}
        </motion.button>
      </form>

      <motion.div
        className="mt-6 pt-6 border-t border-white/10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
      >
        <p className="text-xs text-white/30 text-center">
          Analyzes across 5 dimensions: SEO, Performance, Technology, Keywords, and Content
        </p>
      </motion.div>
    </motion.div>
  );
}

export default AnalysisForm;

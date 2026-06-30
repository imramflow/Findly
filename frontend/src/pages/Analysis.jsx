import React from 'react';
import { useTranslation } from 'react-i18next';
import { motion } from 'framer-motion';

function Analysis({ analysisId }) {
  const { t } = useTranslation();

  return (
    <motion.div
      className="max-w-6xl mx-auto px-4"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <h1 className="text-2xl md:text-3xl font-bold text-white mb-8">
        {t('results.title')}
      </h1>

      <div className="glass rounded-2xl p-8 text-center">
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-400/10 to-indigo-500/10 flex items-center justify-center mx-auto mb-4 border border-white/10">
          <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.3)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>
          </svg>
        </div>
        <p className="text-white/60">Analysis details coming soon. API integration in progress.</p>
      </div>
    </motion.div>
  );
}

export default Analysis;

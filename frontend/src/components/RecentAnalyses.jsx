import React from 'react';
import { useTranslation } from 'react-i18next';
import { motion } from 'framer-motion';

function RecentAnalyses({ analyses }) {
  const { t } = useTranslation();

  const getScoreColor = (score) => {
    if (score >= 90) return 'from-green-400 to-emerald-500';
    if (score >= 70) return 'from-blue-400 to-indigo-500';
    if (score >= 50) return 'from-yellow-400 to-orange-500';
    return 'from-red-400 to-rose-500';
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {analyses.map((analysis, idx) => (
        <motion.div
          key={analysis.jobId}
          className="glass rounded-xl p-5 glass-hover cursor-pointer"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 * idx, duration: 0.3 }}
          whileHover={{ y: -4, scale: 1.01 }}
        >
          <div className="flex items-start justify-between mb-3">
            <div className="flex-1 min-w-0">
              <h3 className="font-semibold text-white truncate">
                {new URL(analysis.url).hostname}
              </h3>
              <p className="text-sm text-white/40 truncate">{analysis.url}</p>
            </div>
            {analysis.score && (
              <div className={`w-10 h-10 rounded-full bg-gradient-to-br ${getScoreColor(analysis.score)} flex items-center justify-center text-sm font-bold text-white flex-shrink-0 ml-3 shadow-lg`}>
                {Math.round(analysis.score)}
              </div>
            )}
          </div>

          <div className="flex items-center gap-3 mb-4">
            <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${
              analysis.status === 'completed'
                ? 'bg-green-500/10 text-green-300 border border-green-500/20'
                : analysis.status === 'processing'
                ? 'bg-blue-500/10 text-blue-300 border border-blue-500/20'
                : analysis.status === 'failed'
                ? 'bg-red-500/10 text-red-300 border border-red-500/20'
                : 'bg-white/5 text-white/40 border border-white/10'
            }`}>
              <span className={`w-1.5 h-1.5 rounded-full ${
                analysis.status === 'completed' ? 'bg-green-400 animate-pulse' :
                analysis.status === 'processing' ? 'bg-blue-400 animate-pulse' :
                analysis.status === 'failed' ? 'bg-red-400' : 'bg-white/30'
              }`} />
              {t(`status.${analysis.status}`)}
            </div>
            <span className="text-xs text-white/30">
              {new Date(analysis.createdAt).toLocaleDateString()}
            </span>
          </div>

          {analysis.status === 'processing' && (
            <div className="mt-3">
              <div className="w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
                <motion.div
                  className="h-full rounded-full bg-gradient-to-r from-blue-400 to-indigo-400"
                  initial={{ width: '0%' }}
                  animate={{ width: `${analysis.progress || 0}%` }}
                  transition={{ duration: 0.5 }}
                />
              </div>
              <p className="text-xs text-white/30 mt-1">{analysis.progress || 0}%</p>
            </div>
          )}

          <div className="flex gap-2 pt-4 border-t border-white/10 mt-4">
            {analysis.status === 'completed' && (
              <>
                <button className="flex-1 btn btn-primary text-xs py-2">{t('history.view')}</button>
                <button className="flex-1 btn btn-secondary text-xs py-2">{t('report.download')}</button>
              </>
            )}
            {analysis.status === 'processing' && (
              <button className="flex-1 btn btn-ghost text-xs py-2 opacity-50 cursor-not-allowed">
                {t('common.analyzing')}
              </button>
            )}
            {analysis.status === 'failed' && (
              <button className="flex-1 btn btn-primary text-xs py-2">{t('common.retry')}</button>
            )}
          </div>
        </motion.div>
      ))}
    </div>
  );
}

export default RecentAnalyses;

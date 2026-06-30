import React from 'react';
import { useTranslation } from 'react-i18next';
import { motion } from 'framer-motion';

function History({ analyses, onDelete }) {
  const { t } = useTranslation();

  if (!analyses || analyses.length === 0) {
    return (
      <motion.div
        className="text-center py-16"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-400/10 to-indigo-500/10 flex items-center justify-center mx-auto mb-6 border border-white/10">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.3)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
          </svg>
        </div>
        <h2 className="text-2xl font-bold text-white mb-2">{t('history.empty')}</h2>
        <p className="text-white/50">{t('common.analyze')} to start building your analysis history.</p>
      </motion.div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4">
      <motion.h1
        className="text-2xl md:text-3xl font-bold text-white mb-8"
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
      >
        {t('history.title')}
      </motion.h1>

      {/* Desktop table */}
      <motion.div
        className="hidden md:block glass rounded-2xl overflow-hidden"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <table className="w-full">
          <thead>
            <tr className="border-b border-white/10">
              <th className="px-6 py-4 text-left text-xs font-semibold text-white/50 uppercase tracking-wider">{t('history.url')}</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-white/50 uppercase tracking-wider">{t('history.date')}</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-white/50 uppercase tracking-wider">{t('history.status')}</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-white/50 uppercase tracking-wider">{t('history.score')}</th>
              <th className="px-6 py-4 text-right text-xs font-semibold text-white/50 uppercase tracking-wider">{t('history.action')}</th>
            </tr>
          </thead>
          <tbody>
            {analyses.map((analysis, idx) => (
              <motion.tr
                key={analysis.jobId}
                className="border-b border-white/5 hover:bg-white/5 transition-colors"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.02 * idx }}
              >
                <td className="px-6 py-4">
                  <a
                    href={analysis.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-300 hover:text-blue-200 hover:underline text-sm font-medium truncate block max-w-xs"
                  >
                    {analysis.url}
                  </a>
                </td>
                <td className="px-6 py-4 text-sm text-white/40">
                  {new Date(analysis.createdAt).toLocaleDateString()}
                </td>
                <td className="px-6 py-4">
                  <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${
                    analysis.status === 'completed'
                      ? 'bg-green-500/10 text-green-300'
                      : analysis.status === 'processing'
                      ? 'bg-blue-500/10 text-blue-300'
                      : analysis.status === 'failed'
                      ? 'bg-red-500/10 text-red-300'
                      : 'bg-white/5 text-white/40'
                  }`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${
                      analysis.status === 'completed' ? 'bg-green-400' :
                      analysis.status === 'processing' ? 'bg-blue-400' :
                      analysis.status === 'failed' ? 'bg-red-400' : 'bg-white/30'
                    }`} />
                    {t(`status.${analysis.status}`)}
                  </span>
                </td>
                <td className="px-6 py-4">
                  {analysis.score ? (
                    <span className="text-white font-semibold">{Math.round(analysis.score)}%</span>
                  ) : (
                    <span className="text-white/20">—</span>
                  )}
                </td>
                <td className="px-6 py-4 text-right">
                  <motion.button
                    onClick={() => onDelete(analysis.jobId)}
                    className="btn btn-danger text-xs py-1.5 px-3"
                    whileHover={{ scale: 1.03 }}
                    whileTap={{ scale: 0.97 }}
                  >
                    {t('history.delete')}
                  </motion.button>
                </td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </motion.div>

      {/* Mobile cards */}
      <div className="md:hidden space-y-4">
        {analyses.map((analysis, idx) => (
          <motion.div
            key={analysis.jobId}
            className="glass rounded-xl p-5"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.03 * idx }}
            whileHover={{ y: -2 }}
          >
            <div className="space-y-3">
              <div>
                <p className="text-xs text-white/40 font-semibold uppercase tracking-wider mb-1">{t('history.url')}</p>
                <a
                  href={analysis.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-300 hover:underline text-sm break-all"
                >
                  {analysis.url}
                </a>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-white/40 font-semibold uppercase tracking-wider mb-1">{t('history.date')}</p>
                  <p className="text-sm text-white/80">{new Date(analysis.createdAt).toLocaleDateString()}</p>
                </div>
                <div>
                  <p className="text-xs text-white/40 font-semibold uppercase tracking-wider mb-1">{t('history.status')}</p>
                  <span className={`inline-flex items-center gap-1.5 px-2 py-1 rounded-full text-xs font-medium ${
                    analysis.status === 'completed'
                      ? 'bg-green-500/10 text-green-300'
                      : analysis.status === 'processing'
                      ? 'bg-blue-500/10 text-blue-300'
                      : analysis.status === 'failed'
                      ? 'bg-red-500/10 text-red-300'
                      : 'bg-white/5 text-white/40'
                  }`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${
                      analysis.status === 'completed' ? 'bg-green-400' :
                      analysis.status === 'processing' ? 'bg-blue-400' :
                      analysis.status === 'failed' ? 'bg-red-400' : 'bg-white/30'
                    }`} />
                    {t(`status.${analysis.status}`)}
                  </span>
                </div>
              </div>

              {analysis.score && (
                <div>
                  <p className="text-xs text-white/40 font-semibold uppercase tracking-wider mb-1">{t('history.score')}</p>
                  <p className="text-lg font-bold text-white">{Math.round(analysis.score)}%</p>
                </div>
              )}

              <div className="flex gap-2 pt-3">
                <button className="flex-1 btn btn-primary text-xs py-2">{t('history.view')}</button>
                <motion.button
                  onClick={() => onDelete(analysis.jobId)}
                  className="flex-1 btn btn-danger text-xs py-2"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  {t('history.delete')}
                </motion.button>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}

export default History;

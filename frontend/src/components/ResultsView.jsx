import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { motion, AnimatePresence } from 'framer-motion';
import ScoreRing from './ScoreRing';

function ResultsView({ analysis, loading, error, onDownloadPDF }) {
  const { t } = useTranslation();
  const [expandedSection, setExpandedSection] = useState(null);

  if (loading) {
    return (
      <motion.div className="glass rounded-2xl p-12 text-center" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <motion.div className="w-12 h-12 border-2 border-blue-400 rounded-full border-t-transparent mx-auto mb-4"
          animate={{ rotate: 360 }} transition={{ duration: 0.8, repeat: Infinity, ease: 'linear' }} />
        <p className="text-white/60">{t('common.analyzing')}</p>
      </motion.div>
    );
  }

  if (error) {
    return (
      <motion.div className="alert alert-error" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}>
        <strong>{t('common.error')}:</strong> {error}
      </motion.div>
    );
  }

  if (!analysis || analysis.status !== 'completed') {
    return (
      <motion.div className="alert alert-warning" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        {t('results.noResults')}
      </motion.div>
    );
  }

  const sections = [
    { key: 'seo', data: analysis.seo, icon: '📊', title: t('seo.title') },
    { key: 'performance', data: analysis.performance, icon: '⚡', title: t('performance.title') },
    { key: 'technology', data: analysis.technology, icon: '🔧', title: t('technology.title') },
    { key: 'content', data: analysis.content, icon: '📝', title: t('content.title') },
  ];

  const toggleSection = (key) => setExpandedSection(expandedSection === key ? null : key);

  return (
    <motion.div className="space-y-6" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <motion.div className="glass rounded-2xl p-6 md:p-8" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
          <div>
            <h2 className="text-xl md:text-2xl font-bold text-white">{new URL(analysis.url).hostname}</h2>
            <p className="text-sm text-white/50 mt-1 break-all">{analysis.url}</p>
            {analysis.completed_at && (
              <p className="text-xs text-white/30 mt-1">{t('results.analyzedAt')}: {new Date(analysis.completed_at).toLocaleString()}</p>
            )}
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-xs text-white/50 uppercase tracking-wider">{t('results.overallScore')}</p>
              <p className="text-3xl font-bold gradient-text">{Math.round(analysis.overall_score || analysis.seo?.score || 0)}</p>
            </div>
            {analysis.status === 'completed' && (
              <motion.button onClick={onDownloadPDF} className="btn btn-primary" whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}>
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
                </svg>
                {t('report.download')}
              </motion.button>
            )}
          </div>
        </div>
        <div className="flex flex-wrap justify-center gap-6 mt-8 pt-6 border-t border-white/10">
          {sections.map((s, idx) => s.data && (
            <ScoreRing key={s.key} score={s.data.score || 0} size={80} strokeWidth={6} label={s.title} delay={0.2 * idx} />
          ))}
        </div>
      </motion.div>

      {sections.map((section, idx) => {
        if (!section.data) return null;
        const isExpanded = expandedSection === section.key;
        const data = section.data;

        return (
          <motion.div key={section.key} className="glass rounded-2xl overflow-hidden" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 * idx }}>
            <button onClick={() => toggleSection(section.key)} className="w-full flex items-center justify-between p-6 hover:bg-white/5 transition-colors">
              <div className="flex items-center gap-3">
                <span className="text-2xl">{section.icon}</span>
                <div className="text-left">
                  <h3 className="text-lg font-semibold text-white">{section.title}</h3>
                  <p className="text-xs text-white/40">Score: <span className="text-white/70 font-medium">{Math.round(data.score || 0)}</span></p>
                </div>
              </div>
              <motion.div animate={{ rotate: isExpanded ? 180 : 0 }} transition={{ duration: 0.2 }} className="text-white/40">
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="6 9 12 15 18 9"/>
                </svg>
              </motion.div>
            </button>
            <AnimatePresence>
              {isExpanded && (
                <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.3 }} className="overflow-hidden">
                  <div className="px-6 pb-6 border-t border-white/10 pt-4">
                    {section.key === 'seo' && <SEOContent data={data} t={t} />}
                    {section.key === 'performance' && <PerformanceContent data={data} t={t} />}
                    {section.key === 'technology' && <TechnologyContent data={data} t={t} />}
                    {section.key === 'content' && <ContentContent data={data} t={t} />}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        );
      })}
    </motion.div>
  );
}

function Badge({ label, value, color = 'blue' }) {
  const colors = {
    green: 'bg-green-500/10 text-green-300 border-green-500/20',
    blue: 'bg-blue-500/10 text-blue-300 border-blue-500/20',
    purple: 'bg-purple-500/10 text-purple-300 border-purple-500/20',
    yellow: 'bg-yellow-500/10 text-yellow-300 border-yellow-500/20',
    red: 'bg-red-500/10 text-red-300 border-red-500/20',
  };
  return (
    <div className={`px-3 py-2 rounded-lg border ${colors[color] || colors.blue}`}>
      <p className="text-xs opacity-70">{label}</p>
      <p className="text-sm font-semibold">{value}</p>
    </div>
  );
}

function SEOContent({ data, t }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {data.https && <Badge label="HTTPS" value={data.https.enabled ? '✅ Enabled' : '❌ Not enabled'} color={data.https.enabled ? 'green' : 'red'} />}
        <Badge label="Canonical URL" value={data.canonical?.present ? '✅ Present' : '⚠️ Missing'} color={data.canonical?.present ? 'green' : 'yellow'} />
        <Badge label="Mobile Optimized" value={data.mobile_optimized?.optimized ? '✅ Yes' : '⚠️ No'} color={data.mobile_optimized?.optimized ? 'green' : 'yellow'} />
        <Badge label="Structured Data" value={data.structured_data?.schema_org ? '✅ Present' : '⚠️ Missing'} color={data.structured_data?.schema_org ? 'green' : 'yellow'} />
        <Badge label="Open Graph" value={data.structured_data?.open_graph ? '✅ Present' : '⚠️ Missing'} color={data.structured_data?.open_graph ? 'green' : 'yellow'} />
        <Badge label="Internal Links" value={data.internal_links || 0} color="blue" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <DetailBox label={t('seo.pageTitle')} value={data.title?.content || 'N/A'} sub={`${data.title?.length || 0} chars`} />
        <DetailBox label={t('seo.metaDescription')} value={data.meta_description?.content || 'N/A'} sub={`${data.meta_description?.length || 0} chars`} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatBox label={t('seo.h1Count')} value={data.heading_structure?.h1_count || 0} />
        <StatBox label={t('seo.h2Count')} value={data.heading_structure?.h2_count || 0} />
        <StatBox label="Total Headings" value={data.heading_structure?.total_headings || 0} />
      </div>

      {data.url_structure?.issues?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-2">URL Issues</h4>
          <div className="space-y-1">
            {data.url_structure.issues.map((issue, i) => (
              <p key={i} className="text-xs text-yellow-400">⚠ {issue}</p>
            ))}
          </div>
        </div>
      )}

      {data.keywords?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-2">{t('seo.keywords')}</h4>
          <div className="flex flex-wrap gap-2">
            {data.keywords.slice(0, 10).map((kw, idx) => (
              <span key={idx} className="px-3 py-1 bg-blue-500/10 text-blue-300 rounded-full text-xs border border-blue-500/20">
                {kw.keyword} <span className="opacity-50">({kw.density})</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {data.recommendations?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-3">{t('seo.recommendations')}</h4>
          <div className="space-y-2">
            {data.recommendations.slice(0, 4).map((rec, idx) => (
              <div key={idx} className="flex gap-2 text-sm bg-white/5 rounded-lg p-3">
                <span className={`flex-shrink-0 mt-0.5 ${rec.priority === 'high' ? 'text-red-400' : rec.priority === 'medium' ? 'text-yellow-400' : 'text-blue-400'}`}>•</span>
                <div>
                  <p className="font-medium text-white/80">{rec.recommendation}</p>
                  <p className="text-white/50 text-xs mt-0.5">{rec.impact}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function PerformanceContent({ data, t }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <Badge label="Compression" value={data.compression?.enabled ? `✅ ${data.compression.type}` : '❌ Not enabled'} color={data.compression?.enabled ? 'green' : 'red'} />
        <Badge label="Total Requests" value={data.request_count?.total_requests || 0} color="blue" />
        <Badge label="Total Size" value={`${data.page_size?.total_size_mb || 0} MB`} color={data.page_size?.total_size_mb > 1 ? 'yellow' : 'green'} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <StatBox label={t('performance.pageSize')} value={`${data.page_size?.html_size_kb || 0} KB`} sub="HTML" />
        <StatBox label={t('performance.images')} value={data.image_optimization?.total_images || 0} sub={`Alt: ${data.image_optimization?.alt_coverage || '0%'}`} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatBox label="CSS Files" value={data.resource_optimization?.css_files || 0} />
        <StatBox label="JS Files" value={data.resource_optimization?.js_files || 0} />
        <StatBox label="Font Files" value={data.resource_optimization?.font_files || 0} />
      </div>

      {data.render_blocking?.has_blocking_js && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-2">Render-Blocking Resources</h4>
          <p className="text-xs text-yellow-400">{data.render_blocking.render_blocking_resources} resources blocking render</p>
        </div>
      )}

      {data.core_web_vitals_estimate && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-3">{t('performance.coreWebVitals')}</h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <DetailBox label={t('performance.lcp')} value={`${data.core_web_vitals_estimate.lcp?.estimate_ms || 0}ms`} sub={`Rating: ${data.core_web_vitals_estimate.lcp?.rating}`} />
            <DetailBox label={t('performance.fid')} value={`${data.core_web_vitals_estimate.fid?.estimate_ms || 0}ms`} sub={`Rating: ${data.core_web_vitals_estimate.fid?.rating}`} />
            <DetailBox label={t('performance.cls')} value={data.core_web_vitals_estimate.cls?.estimate || 0} sub={`Rating: ${data.core_web_vitals_estimate.cls?.rating}`} />
          </div>
        </div>
      )}

      {data.recommendations?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-3">{t('performance.recommendations')}</h4>
          <div className="space-y-2">
            {data.recommendations.slice(0, 4).map((rec, idx) => (
              <div key={idx} className="flex gap-2 text-sm bg-white/5 rounded-lg p-3">
                <span className={`flex-shrink-0 mt-0.5 ${rec.priority === 'high' ? 'text-red-400' : 'text-yellow-400'}`}>•</span>
                <div>
                  <p className="font-medium text-white/80">{rec.recommendation}</p>
                  <p className="text-white/50 text-xs mt-0.5">{rec.impact}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function TechnologyContent({ data, t }) {
  const techCategories = [
    { key: 'cms', label: t('technology.cms'), color: 'blue' },
    { key: 'frameworks', label: t('technology.frameworks'), color: 'purple' },
    { key: 'javascript_libraries', label: 'JS Libraries', color: 'indigo' },
    { key: 'analytics', label: t('technology.analytics'), color: 'green' },
    { key: 'cdns', label: t('technology.cdns'), color: 'yellow' },
    { key: 'other_tools', label: t('technology.otherTools'), color: 'gray' },
  ];

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <Badge label="Technologies Detected" value={data.summary?.total_technologies || 0} color={data.summary?.total_technologies > 0 ? 'green' : 'yellow'} />
        <Badge label="Server" value={data.servers?.[0] || 'Unknown'} color="blue" />
        <Badge label="Hosting" value={data.hosting || 'Unknown'} color="purple" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {techCategories.map((cat) => {
          const items = data[cat.key];
          if (!items || items.length === 0) {
            return (
              <div key={cat.key} className="bg-white/5 rounded-lg p-4 opacity-50">
                <p className="text-xs font-medium text-white/50 uppercase tracking-wider mb-1">{cat.label}</p>
                <p className="text-xs text-white/30">None detected</p>
              </div>
            );
          }
          return (
            <div key={cat.key} className="bg-white/5 rounded-lg p-4">
              <p className="text-xs font-medium text-white/50 uppercase tracking-wider mb-2">{cat.label}</p>
              <div className="space-y-1">
                {items.map((tech, idx) => (
                  <p key={idx} className="text-sm text-white/70 flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-green-400/60 flex-shrink-0" />
                    {tech}
                  </p>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {data.recommendations?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-3">Recommendations</h4>
          <div className="space-y-2">
            {data.recommendations.map((rec, idx) => (
              <div key={idx} className="flex gap-2 text-sm bg-white/5 rounded-lg p-3">
                <span className={`flex-shrink-0 mt-0.5 ${rec.priority === 'high' ? 'text-red-400' : 'text-blue-400'}`}>•</span>
                <div>
                  <p className="font-medium text-white/80">{rec.recommendation}</p>
                  <p className="text-white/50 text-xs mt-0.5">{rec.impact}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function ContentContent({ data, t }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <Badge label="Sentiment" value={data.sentiment?.sentiment || 'N/A'} color={data.sentiment?.sentiment === 'positive' ? 'green' : data.sentiment?.sentiment === 'negative' ? 'red' : 'yellow'} />
        <Badge label="Readability" value={data.readability?.readability || 'N/A'} color="blue" />
        <Badge label="Content Ratio" value={`${data.content_ratio?.ratio_percent || 0}%`} color={data.content_ratio?.assessment === 'Good' ? 'green' : data.content_ratio?.assessment === 'Average' ? 'yellow' : 'red'} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatBox label={t('content.wordCount')} value={data.word_count?.total || 0} sub={`${data.word_count?.sentences || 0} sentences`} />
        <DetailBox label={t('content.readability')} value={data.readability?.readability || 'N/A'} sub={`Grade ${data.readability?.grade_level || 'N/A'} · ${data.readability?.flesch_reading_ease || 'N/A'} Flesch`} />
        <DetailBox label={t('content.sentiment')} value={data.sentiment?.sentiment || 'N/A'} sub={`Polarity: ${data.sentiment?.polarity || 0} (${data.sentiment?.method || 'basic'})`} />
      </div>

      {data.ngrams?.bigrams?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-2">Key Phrases</h4>
          <div className="flex flex-wrap gap-2">
            {data.ngrams.bigrams.map((bg, idx) => (
              <span key={idx} className="px-3 py-1 bg-purple-500/10 text-purple-300 rounded-full text-xs border border-purple-500/20">
                {bg}
              </span>
            ))}
          </div>
        </div>
      )}

      {data.topics?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-2">{t('content.topics')}</h4>
          <div className="flex flex-wrap gap-2">
            {data.topics.map((topic, idx) => (
              <span key={idx} className="px-3 py-1 bg-purple-500/10 text-purple-300 rounded-full text-xs border border-purple-500/20">
                {topic}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatBox label="Text Characters" value={data.content_ratio?.text_characters || 0} />
        <StatBox label="Avg Word Length" value={`${data.word_count?.average_word_length || 0}`} sub="chars" />
        <StatBox label="Unique Words" value={data.uniqueness?.unique_words || 0} sub={`${data.uniqueness?.unique_word_ratio || '0%'}`} />
      </div>

      {data.recommendations?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-white/70 mb-3">{t('content.recommendations')}</h4>
          <div className="space-y-2">
            {data.recommendations.map((rec, idx) => (
              <div key={idx} className="flex gap-2 text-sm bg-white/5 rounded-lg p-3">
                <span className={`flex-shrink-0 mt-0.5 ${rec.priority === 'high' ? 'text-red-400' : 'text-yellow-400'}`}>•</span>
                <div>
                  <p className="font-medium text-white/80">{rec.recommendation}</p>
                  <p className="text-white/50 text-xs mt-0.5">{rec.impact}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function DetailBox({ label, value, sub }) {
  return (
    <div className="bg-white/5 rounded-lg p-4 border-l-2 border-blue-500/40">
      <p className="text-xs text-white/50 uppercase tracking-wider font-medium mb-1">{label}</p>
      <p className="text-sm text-white/90 font-medium break-words">{value}</p>
      {sub && <p className="text-xs text-white/40 mt-1">{sub}</p>}
    </div>
  );
}

function StatBox({ label, value, sub }) {
  return (
    <div className="bg-white/5 rounded-lg p-4">
      <p className="text-xs text-white/50 uppercase tracking-wider font-medium mb-1">{label}</p>
      <p className="text-2xl font-bold text-white">{value}</p>
      {sub && <p className="text-xs text-white/40 mt-1">{sub}</p>}
    </div>
  );
}

export default ResultsView;

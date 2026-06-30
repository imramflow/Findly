import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { motion, AnimatePresence } from 'framer-motion';
import Home from './pages/Home';
import History from './pages/History';
import './App.css';

const pageVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -20 },
};

function App() {
  const { t, i18n } = useTranslation();
  const [currentPage, setCurrentPage] = useState('home');
  const [analyses, setAnalyses] = useState([]);
  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem('analyses');
    if (saved) setAnalyses(JSON.parse(saved));
  }, []);

  useEffect(() => {
    localStorage.setItem('analyses', JSON.stringify(analyses));
  }, [analyses]);

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 10);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleLanguageChange = (lang) => {
    i18n.changeLanguage(lang);
  };

  const addAnalysis = (analysis) => {
    setAnalyses([analysis, ...analyses]);
    setCurrentPage('home');
  };

  const deleteAnalysis = (analysisId) => {
    setAnalyses(analyses.filter((a) => a.jobId !== analysisId));
  };

  const isRTL = i18n.language === 'ar';

  return (
    <div className={`app ${isRTL ? 'rtl' : 'ltr'}`} dir={isRTL ? 'rtl' : 'ltr'}>
      {/* Header */}
      <header className={`fixed top-0 left-0 right-0 z-40 transition-all duration-300 ${
        isScrolled
          ? 'bg-gray-900/80 backdrop-blur-xl border-b border-white/10 shadow-lg shadow-black/10'
          : 'bg-transparent'
      }`}>
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <motion.div
            className="flex items-center gap-3 cursor-pointer"
            onClick={() => setCurrentPage('home')}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-400 to-indigo-500 flex items-center justify-center text-white font-bold text-sm shadow-lg shadow-blue-500/20">
              F
            </div>
            <div>
              <h1 className="text-lg font-bold text-white leading-tight">{t('common.appName')}</h1>
              <p className="text-[10px] text-white/40 leading-tight hidden sm:block">{t('common.appTitle')}</p>
            </div>
          </motion.div>

          <nav className="flex items-center gap-2">
            <NavButton
              label={t('navigation.home')}
              active={currentPage === 'home'}
              onClick={() => setCurrentPage('home')}
            />
            <NavButton
              label={t('navigation.history')}
              active={currentPage === 'history'}
              onClick={() => setCurrentPage('history')}
            />

            <div className="h-5 w-px bg-white/10 mx-2" />

            {['en', 'fr', 'ar'].map((lang) => (
              <motion.button
                key={lang}
                onClick={() => handleLanguageChange(lang)}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition-all ${
                  i18n.language === lang
                    ? 'bg-white/10 text-white'
                    : 'text-white/40 hover:text-white/60 hover:bg-white/5'
                }`}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {lang.toUpperCase()}
              </motion.button>
            ))}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content pt-16">
        <AnimatePresence mode="wait">
          <motion.div
            key={currentPage}
            variants={pageVariants}
            initial="initial"
            animate="animate"
            exit="exit"
            transition={{ duration: 0.25 }}
          >
            {currentPage === 'home' && (
              <Home onAnalysisStart={addAnalysis} recentAnalyses={analyses.slice(0, 3)} />
            )}
            {currentPage === 'history' && (
              <History analyses={analyses} onDelete={deleteAnalysis} />
            )}
          </motion.div>
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/5 mt-20">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-400 to-indigo-500 flex items-center justify-center text-white font-bold text-xs">
                F
              </div>
              <div>
                <p className="text-sm text-white/60">
                  &copy; 2026 {t('common.appName')}
                </p>
                <p className="text-xs text-white/30">{t('common.appTitle')}</p>
              </div>
            </div>
            <p className="text-xs text-white/20">
              AI-powered competitor analysis for modern marketing teams
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

function NavButton({ label, active, onClick }) {
  return (
    <motion.button
      onClick={onClick}
      className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
        active
          ? 'bg-white/10 text-white shadow-sm'
          : 'text-white/50 hover:text-white/70 hover:bg-white/5'
      }`}
      whileHover={{ scale: 1.03 }}
      whileTap={{ scale: 0.97 }}
    >
      {label}
    </motion.button>
  );
}

export default App;

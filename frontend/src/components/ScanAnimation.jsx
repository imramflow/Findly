import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const SCAN_STEPS = [
  { key: 'seo', label: 'SEO Analysis', icon: '📊' },
  { key: 'performance', label: 'Performance Analysis', icon: '⚡' },
  { key: 'technology', label: 'Technology Detection', icon: '🔧' },
  { key: 'content', label: 'Content Analysis', icon: '📝' },
];

function ScanAnimation({ progress = 0, status = 'processing', currentStep = '' }) {
  const [activeStepIndex, setActiveStepIndex] = useState(-1);

  useEffect(() => {
    const stepIndex = SCAN_STEPS.findIndex((s) => s.key === currentStep);
    if (stepIndex >= 0) setActiveStepIndex(stepIndex);
    else if (progress > 0 && progress < 25) setActiveStepIndex(0);
    else if (progress >= 25 && progress < 50) setActiveStepIndex(1);
    else if (progress >= 50 && progress < 75) setActiveStepIndex(2);
    else if (progress >= 75 && progress < 100) setActiveStepIndex(3);
    else if (progress >= 100) setActiveStepIndex(4);
  }, [progress, currentStep]);

  const isDone = status === 'completed';
  const isFailed = status === 'failed';

  return (
    <motion.div
      className="fixed inset-0 z-50 flex items-center justify-center"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.3 }}
    >
      <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-blue-900 to-indigo-900" />
      <div className="absolute inset-0 backdrop-blur-sm" />

      {/* Animated background particles */}
      <div className="absolute inset-0 overflow-hidden">
        {[...Array(20)].map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-1 h-1 bg-white/20 rounded-full"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
            }}
            animate={{
              y: [0, -30, 0],
              opacity: [0.2, 0.8, 0.2],
              scale: [1, 1.5, 1],
            }}
            transition={{
              duration: 2 + Math.random() * 3,
              repeat: Infinity,
              delay: Math.random() * 2,
            }}
          />
        ))}
      </div>

      <div className="relative z-10 flex flex-col items-center gap-8 px-4 w-full max-w-md">
        {/* Pulsing radar animation */}
        <div className="relative flex items-center justify-center">
          <motion.div
            className="absolute w-48 h-48 rounded-full border-2 border-blue-400/30"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [0.3, 0, 0.3],
            }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeOut' }}
          />
          <motion.div
            className="absolute w-36 h-36 rounded-full border-2 border-blue-400/40"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [0.4, 0, 0.4],
            }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeOut', delay: 0.3 }}
          />
          <motion.div
            className="absolute w-24 h-24 rounded-full border-2 border-blue-400/50"
            animate={{
              scale: [1, 1.3, 1],
              opacity: [0.5, 0, 0.5],
            }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeOut', delay: 0.6 }}
          />
          <motion.div
            className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-400 to-indigo-500 flex items-center justify-center shadow-lg shadow-blue-500/30"
            animate={{
              scale: isDone ? [1, 1.1, 1] : [1, 1.05, 1],
              boxShadow: isDone
                ? ['0 0 20px rgba(34,197,94,0.3)', '0 0 40px rgba(34,197,94,0.5)', '0 0 20px rgba(34,197,94,0.3)']
                : ['0 0 20px rgba(59,130,246,0.3)', '0 0 40px rgba(59,130,246,0.5)', '0 0 20px rgba(59,130,246,0.3)'],
            }}
            transition={{ duration: 1.5, repeat: Infinity }}
          >
            {isDone ? (
              <motion.span
                className="text-3xl"
                initial={{ scale: 0 }}
                animate={{ scale: 1, rotate: [0, 10, 0] }}
                transition={{ type: 'spring', stiffness: 200 }}
              >
                ✓
              </motion.span>
            ) : isFailed ? (
              <span className="text-2xl text-white">✕</span>
            ) : (
              <motion.div
                className="w-6 h-6 border-2 border-white rounded-full border-t-transparent"
                animate={{ rotate: 360 }}
                transition={{ duration: 0.8, repeat: Infinity, ease: 'linear' }}
              />
            )}
          </motion.div>
        </div>

        {/* Title */}
        <div className="text-center">
          <motion.h2
            className="text-2xl font-bold text-white mb-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            {isDone
              ? 'Analysis Complete'
              : isFailed
              ? 'Analysis Failed'
              : 'Analyzing Your Competitor'}
          </motion.h2>
          <motion.p
            className="text-sm text-blue-200/70"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4 }}
          >
            {isDone
              ? 'All insights are ready for you'
              : isFailed
              ? 'Something went wrong during analysis'
              : 'Please wait while we scan the website'}
          </motion.p>
        </div>

        {/* Progress bar */}
        <div className="w-full">
          <div className="w-full h-2 bg-white/10 rounded-full overflow-hidden">
            <motion.div
              className="h-full rounded-full bg-gradient-to-r from-blue-400 via-indigo-400 to-purple-400"
              initial={{ width: '0%' }}
              animate={{ width: `${isDone ? 100 : progress}%` }}
              transition={{ duration: 0.5, ease: 'easeOut' }}
            />
          </div>
          <motion.p
            className="text-right text-xs text-blue-200/50 mt-1"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            {isDone ? '100%' : `${Math.round(progress)}%`}
          </motion.p>
        </div>

        {/* Steps timeline */}
        <div className="w-full space-y-2">
          {SCAN_STEPS.map((step, idx) => {
            const isActive = idx === activeStepIndex;
            const isCompleted = idx < activeStepIndex || isDone;
            const isCurrent = isActive && !isDone && !isFailed;

            return (
              <motion.div
                key={step.key}
                className="flex items-center gap-3 px-4 py-2 rounded-lg"
                initial={{ opacity: 0, x: -20 }}
                animate={{
                  opacity: 1,
                  x: 0,
                  backgroundColor: isCurrent
                    ? 'rgba(59,130,246,0.15)'
                    : isCompleted
                    ? 'rgba(34,197,94,0.1)'
                    : 'rgba(255,255,255,0.03)',
                }}
                transition={{ delay: 0.1 * idx }}
              >
                <div className="w-6 h-6 rounded-full flex items-center justify-center text-xs flex-shrink-0">
                  {isCompleted ? (
                    <motion.span
                      className="text-green-400"
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ type: 'spring', stiffness: 300 }}
                    >
                      ✓
                    </motion.span>
                  ) : isCurrent ? (
                    <motion.div
                      className="w-4 h-4 border-2 border-blue-400 rounded-full border-t-transparent"
                      animate={{ rotate: 360 }}
                      transition={{ duration: 0.6, repeat: Infinity, ease: 'linear' }}
                    />
                  ) : (
                    <span className="text-white/30">○</span>
                  )}
                </div>
                <span
                  className={`text-sm ${
                    isCompleted
                      ? 'text-green-300'
                      : isCurrent
                      ? 'text-blue-200 font-medium'
                      : 'text-white/40'
                  }`}
                >
                  {step.icon} {step.label}
                </span>
              </motion.div>
            );
          })}
        </div>
      </div>
    </motion.div>
  );
}

export default ScanAnimation;

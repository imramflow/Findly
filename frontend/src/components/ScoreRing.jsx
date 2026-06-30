import React, { useEffect, useState } from 'react';
import { motion, useMotionValue, useTransform, animate } from 'framer-motion';

function ScoreRing({ score = 0, size = 100, strokeWidth = 8, label = '', delay = 0 }) {
  const [isVisible, setIsVisible] = useState(false);
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const clampedScore = Math.min(100, Math.max(0, score));

  const progress = useMotionValue(0);
  const strokeDashoffset = useTransform(progress, (val) => circumference * (1 - val / 100));

  const getColor = (s) => {
    if (s >= 90) return '#22c55e';
    if (s >= 70) return '#3b82f6';
    if (s >= 50) return '#eab308';
    return '#ef4444';
  };

  const color = getColor(clampedScore);

  useEffect(() => {
    setIsVisible(true);
    const controls = animate(progress, clampedScore, {
      duration: 1.2,
      delay,
      ease: 'easeOut',
    });
    return controls.stop;
  }, [clampedScore, delay, progress]);

  return (
    <motion.div
      className="flex flex-col items-center gap-2"
      initial={{ opacity: 0, scale: 0.5 }}
      animate={isVisible ? { opacity: 1, scale: 1 } : {}}
      transition={{ duration: 0.5, delay }}
    >
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.1)"
            strokeWidth={strokeWidth}
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            style={{ strokeDashoffset }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <motion.span
            className="text-2xl font-bold text-white"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: delay + 0.5 }}
          >
            {Math.round(clampedScore)}
          </motion.span>
        </div>
      </div>
      {label && (
        <span className="text-xs font-medium text-white/70 uppercase tracking-wider">{label}</span>
      )}
    </motion.div>
  );
}

export default ScoreRing;

import React, { useEffect, useState } from 'react';
import { motion, animate, useMotionValue, useTransform } from 'framer-motion';

function AnimatedCounter({ from = 0, to = 100, duration = 1.5, delay = 0, suffix = '', className = '' }) {
  const [isReady, setIsReady] = useState(false);
  const count = useMotionValue(from);
  const rounded = useTransform(count, (val) => Math.round(val));

  useEffect(() => {
    setIsReady(true);
    const controls = animate(count, to, {
      duration,
      delay,
      ease: 'easeOut',
    });
    return controls.stop;
  }, [to, duration, delay, count]);

  return (
    <motion.span
      className={className}
      initial={{ opacity: 0, y: 20 }}
      animate={isReady ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.4, delay }}
    >
      <motion.span>{rounded}</motion.span>{suffix}
    </motion.span>
  );
}

export default AnimatedCounter;

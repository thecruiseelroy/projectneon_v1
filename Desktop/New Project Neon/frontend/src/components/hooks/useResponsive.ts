import { useState, useEffect, useRef } from 'react';

export const useResponsive = () => {
  const [isMobile, setIsMobile] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const prevIsMobileRef = useRef(false);

  useEffect(() => {
    const checkMobile = () => {
      const mobile = window.innerWidth <= 768;
      const prevMobile = prevIsMobileRef.current;
      prevIsMobileRef.current = mobile;

      setIsMobile(mobile);
      // Auto-hide sidebar on mobile, show on desktop
      setIsSidebarOpen(!mobile);

      // Handle transition logic
      if (prevMobile && !mobile) {
        // Switching from mobile to desktop - show sidebar
        setIsSidebarOpen(true);
      } else if (!prevMobile && mobile) {
        // Switching from desktop to mobile - hide sidebar
        setIsSidebarOpen(false);
      }
    };

    checkMobile();

    const handleResize = () => {
      checkMobile();
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return {
    isMobile,
    isSidebarOpen,
    setIsSidebarOpen
  };
};

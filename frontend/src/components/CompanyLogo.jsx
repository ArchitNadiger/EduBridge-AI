import React, { useState } from 'react';

/**
 * Company logo with a fallback chain, so every company shows something recognisable:
 *   1) logo URL supplied by the job source (e.g. Remotive)
 *   2) the company's favicon via Google's favicon service, using its web domain
 *   3) DuckDuckGo's icon service
 *   4) coloured initials
 * Logos are loaded at runtime (never stored) and remain trademarks of their owners.
 */
export function CompanyLogo({ name, url, domain, size = 46, className = '' }) {
  const sources = [
    url,
    domain && `https://www.google.com/s2/favicons?domain=${domain}&sz=128`,
    domain && `https://icons.duckduckgo.com/ip3/${domain}.ico`,
  ].filter(Boolean);
  const [i, setI] = useState(0);
  const initials = (name || '?').split(/\s+/).slice(0, 2).map((w) => w[0]?.toUpperCase() || '').join('');
  const hue = [...(name || 'x')].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
  const box = { width: size, height: size, borderRadius: Math.round(size / 4.2), flexShrink: 0 };
  if (i < sources.length) {
    return (
      <img
        className={`job-logo ${className}`}
        style={box}
        src={sources[i]}
        alt={`${name} logo`}
        loading="lazy"
        referrerPolicy="no-referrer"
        onError={() => setI(i + 1)}
      />
    );
  }
  return (
    <div className={`job-logo job-logo-fallback ${className}`} style={{ ...box, background: `hsl(${hue} 45% 38%)`, fontSize: size * 0.36 }} aria-label={`${name} logo placeholder`}>
      {initials}
    </div>
  );
}

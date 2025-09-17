import React, { useMemo, useState, useEffect } from 'react';
import { UserHeaderProps } from '../../types/components';
import './UserHeader.css';

const UserHeader: React.FC<UserHeaderProps> = ({ user, onSignOut }) => {
  // Prefer user's photoURL; fallback to default avatar asset
  const fallbackAsset = '/default-avatar.svg';
  const initialSrc = useMemo(() => user.photoURL || fallbackAsset, [user.photoURL]);
  const [avatarSrc, setAvatarSrc] = useState<string>(initialSrc);

  // Update avatar when user changes
  useEffect(() => {
    setAvatarSrc(initialSrc);
  }, [initialSrc]);

  const handleImgError: React.ReactEventHandler<HTMLImageElement> = (e) => {
    const img = e.currentTarget;
    // Prevent infinite error loop
    img.onerror = null;
    if (avatarSrc !== fallbackAsset) {
      // User photo failed -> switch to fallback asset (single retry)
      setAvatarSrc(fallbackAsset);
    } else {
      // Fallback asset missing -> switch to inline SVG data once
      const svg = encodeURIComponent(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n' +
          '<circle cx="32" cy="32" r="32" fill="#e0e0e0"/>\n' +
          '<circle cx="32" cy="26" r="12" fill="#9e9e9e"/>\n' +
          '<path d="M12 56c4-10 14-16 20-16s16 6 20 16" fill="#9e9e9e"/>\n' +
        '</svg>'
      );
      setAvatarSrc(`data:image/svg+xml;charset=utf-8,${svg}`);
    }
  };

  return (
    <header className="app-header">
      <div className="header-content">
        <div className="header-left">
          <h1 className="app-title">チーム開発学習システム</h1>
        </div>
        
        <div className="header-right">
          <div className="user-info">
            <img 
              src={avatarSrc}
              alt={`${user.displayName}のプロフィール`}
              className="user-avatar"
              onError={handleImgError}
            />
            <div className="user-details">
              <span className="user-name">{user.displayName}</span>
              <span className="user-email">{user.email}</span>
            </div>
          </div>
          
          <button 
            onClick={onSignOut}
            className="signout-button"
            aria-label="サインアウト"
          >
            <svg 
              className="signout-icon" 
              viewBox="0 0 24 24" 
              width="18" 
              height="18"
              fill="currentColor"
            >
              <path d="M17 7l-1.41 1.41L18.17 11H8v2h10.17l-2.58 2.59L17 17l5-5zM4 5h8V3H4c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h8v-2H4V5z"/>
            </svg>
            <span className="signout-text">サインアウト</span>
          </button>
        </div>
      </div>
    </header>
  );
};

export default UserHeader;

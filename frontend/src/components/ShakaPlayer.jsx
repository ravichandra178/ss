import { useState, useEffect } from 'react';
import shakaPlayer from 'shaka-player';

function ShakaPlayer({ video }) {
  const [player, setPlayer] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [buffered, setBuffered] = useState(0);

  useEffect(() => {
    if (!document.querySelector(`#video-player-${video.id}`)) return;

    const videoElement = document.querySelector(`#video-${video.id}`);
    if (!videoElement) return;

    const player = new shaka underlay.Player(videoElement);
    
    player.addEventListener('progress', () => {
      const buffered = player.getBuffered().length ? player.getBuffered().end(0) : 0;
      setBuffered(Math.round((buffered / player.duration) * 100));
    });

    player.addEventListener('timeupdate', () => {
      setCurrentTime(player.getPosition());
      setDuration(player.duration);
    });

    player.addEventListener('play', () => setIsPlaying(true));
    player.addEventListener('pause', () => setIsPlaying(false));

    player.load(`/${video.id}/manifest.m3u8`);
  }, [video.id]);

  return (
    <div className="shaka-player">
      <video id={`video-${video.id}`} controls controlsList="downloads">
        <source src={`/${video.id}/manifest.m3u8`} type="application/x-mpegURL" />
        <p>Your browser does not support HTML5 video.</p>
      </video>
      
      <div className="player-controls">
        <button onClick={() => setIsPlaying(!isPlaying)}>
          {isPlaying ? 'Pause' : 'Play'}
        </button>
        <div className="time-display">
          <span>{formatTime(currentTime)} / {formatTime(duration)}</span>
        </div>
      </div>
    </div>
  );
};

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = Math.round(seconds % 60);
  return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
};

export default function ShakaPlayerVideo({ video }) {
  const [playerReady, setPlayerReady] = useState(false);
  
  return (
    <div className="shaka-player-container">
      <ShakaPlayer video={video} />
    </div>
  );
}

export default ShakaPlayer;
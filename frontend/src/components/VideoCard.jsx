import { useState } from 'react';
import { useShakaPlayer } from '../api';
import ShakaPlayer from 'shaka-player';

function VideoCard({ video }) {
  const [quality, setQuality] = useState('1080p');
  const [isPlaying, setIsPlaying] = useState(false);
  const { player, setPlayer } = useShakaPlayer(video.id);

  const handlePlay = () => setIsPlaying(true);
  const handlePause = () => setIsPlaying(false);

  return (
    <div className="video-card" onClick={handlePlay}>
      <div className="video-thumbnail">
        <img 
          src={`/poster/${video.id}`} 
          alt={video.title} 
          className="video-thumbnail-img"
        />
        <div className="video-duration">
          {Math.round(video.duration / 60)}:${String(Math.round(video.duration % 60)).padStart(2, '0')}
        </div>
      </div>
      <div className="video-info">
        <h3 className="video-title">{video.title}</h3>
        <p className="video-meta">
          {video.duration ? `${Math.round(video.duration / 60)}m ${String(Math.round(video.duration % 60)).padStart(2, '0')}m` : 'N/A'}
        </p>
        <p className="video-meta">{video.title}</p>
      </div>
    </div>
  );
}

export default VideoCard;
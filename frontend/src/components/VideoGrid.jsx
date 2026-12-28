import { useState } from 'react';
import { useApi } from '../api';
import VideoCard from './VideoCard';
import { useNavigate } from 'react-router-dom';

function VideoGrid({ videos }) {
  const navigate = useNavigate();
  const [selectedVideo, setSelectedVideo] = useState(null);

  const handleVideoSelect = (video) => {
    setSelectedVideo(video);
    // navigate(`/video/${video.id}`);
  };

  return (
    <div className="video-grid">
      {videos.map((video) => (
        <VideoCard
          key={video.id}
          video={video}
          onSelect={handleVideoSelect}
        />
      </div>
    </div>
  );
}

export default VideoGrid;
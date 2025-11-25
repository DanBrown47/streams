import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { videoService, authService } from '../services/api';
import VideoPlayer from './VideoPlayer';
import './Home.css';

function Home() {
  const [videos, setVideos] = useState([]);
  const [currentVideo, setCurrentVideo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [user, setUser] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchUserProfile();
    fetchVideos();
  }, []);

  const fetchUserProfile = async () => {
    try {
      const profile = await authService.getProfile();
      setUser(profile);
    } catch (error) {
      console.error('Error fetching profile:', error);
    }
  };

  const fetchVideos = async () => {
    try {
      const data = await videoService.getVideos();
      setVideos(data);
      if (data.length > 0) {
        const detailedVideo = await videoService.getVideoDetail(data[0].id);
        setCurrentVideo(detailedVideo);
      }
    } catch (error) {
      console.error('Error fetching videos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleVideoSelect = async (video) => {
    try {
      const detailedVideo = await videoService.getVideoDetail(video.id);
      setCurrentVideo(detailedVideo);
    } catch (error) {
      console.error('Error fetching video details:', error);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    navigate('/login');
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="loader"></div>
      </div>
    );
  }

  return (
    <div className="home">
      <nav className="navbar">
        <div className="navbar-left">
          <h1 className="navbar-logo">STREAMFLIX</h1>
        </div>
        <div className="navbar-right">
          <span className="user-name">{user?.username}</span>
          <button onClick={handleLogout} className="logout-button">
            Sign Out
          </button>
        </div>
      </nav>

      {currentVideo && (
        <div className="featured-video">
          <div className="video-container">
            <VideoPlayer
              videoId={currentVideo.id}
              title={currentVideo.title}
            />
          </div>
          <div className="video-info">
            <h2 className="video-title">{currentVideo.title}</h2>
            <div className="video-metadata">
              <span className="video-year">{currentVideo.year}</span>
              <span className="video-rating">{currentVideo.rating}</span>
              <span className="video-genre">{currentVideo.genre}</span>
              <span className="video-views">{currentVideo.views} views</span>
            </div>
            <p className="video-description">{currentVideo.description}</p>
          </div>
        </div>
      )}

      <div className="video-list-section">
        <h3 className="section-title">Available Content</h3>
        <div className="video-grid">
          {videos.map((video) => (
            <div
              key={video.id}
              className={`video-card ${currentVideo?.id === video.id ? 'active' : ''}`}
              onClick={() => handleVideoSelect(video)}
            >
              <div className="video-thumbnail">
                {video.thumbnail ? (
                  <img src={video.thumbnail} alt={video.title} />
                ) : (
                  <div className="placeholder-thumbnail">
                    <span className="play-icon">▶</span>
                  </div>
                )}
              </div>
              <div className="video-card-info">
                <h4 className="video-card-title">{video.title}</h4>
                <div className="video-card-metadata">
                  <span>{video.year}</span>
                  <span>{video.genre}</span>
                  <span>{video.views} views</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Home;

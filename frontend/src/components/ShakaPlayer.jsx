import { useEffect, useRef, useState } from 'react';

function formatShakaError(error) {
  const detail = error?.detail || error;
  if (detail?.code === 1002 && Array.isArray(detail.data)) {
    const [uri, cause, requestType] = detail.data;
    let safeLocation = '';
    try {
      const requestUrl = new URL(uri, window.location.href);
      safeLocation = `${requestUrl.host}${requestUrl.pathname}`;
    } catch {
      safeLocation = 'stream resource';
    }

    const causeMessage = cause?.message || (typeof cause === 'string' ? cause : 'Browser blocked the request');
    const typeLabel = requestType ? ` (${requestType})` : '';
    return `Network request failed${typeLabel} at ${safeLocation}: ${causeMessage}`;
  }

  if (
    detail?.code === 4032 &&
    typeof MediaSource !== 'undefined' &&
    !MediaSource.isTypeSupported('audio/mp4; codecs="mp4a.40.2"')
  ) {
    return 'This browser does not support the AAC audio in this stream. Open the app in a browser with AAC support or use a compatible video encode.';
  }

  const code = detail?.code ? `Shaka error ${detail.code}` : '';
  const message = detail?.message || error?.message || '';
  const extra = Array.isArray(detail?.data)
    ? detail.data.filter((value) => typeof value === 'string').join(' ')
    : '';
  return [code, message, extra].filter(Boolean).join(': ') || 'Unable to load this video.';
}

function ShakaPlayer({ video }) {
  const videoRef = useRef(null);
  const [playbackError, setPlaybackError] = useState('');

  useEffect(() => {
    const videoElement = videoRef.current;
    if (!videoElement || !video.stream_url) return undefined;

    let player;
    let mounted = true;
    let nativeHlsFallbackAttempted = false;
    const streamUrl = new URL(video.stream_url, window.location.href);
    const isProgressiveVideo = /\.(mp4|webm|mov)$/i.test(streamUrl.pathname);
    const isNativeHls = /\.m3u8$/i.test(streamUrl.pathname) &&
      videoElement.canPlayType('application/vnd.apple.mpegurl') !== '';

    async function loadWithShaka() {
      const shaka = (await import('shaka-player')).default;
      if (!mounted) return;
      shaka.polyfill.installAll();
      if (!shaka.Player.isBrowserSupported()) {
        throw new Error('This browser does not support adaptive HLS/DASH playback.');
      }

      player = new shaka.Player(videoElement);
      player.addEventListener('error', (event) => {
        if (mounted) setPlaybackError(formatShakaError(event.detail));
      });
      await player.load(video.stream_url);
    }

    function handleVideoError() {
      if (!mounted) return;
      const code = videoElement.error?.code;
      if (isNativeHls && code === 4 && !nativeHlsFallbackAttempted) {
        nativeHlsFallbackAttempted = true;
        videoElement.removeAttribute('src');
        videoElement.load();
        loadWithShaka().catch((error) => {
          if (mounted) setPlaybackError(formatShakaError(error));
        });
        return;
      }

      const reasons = {
        1: 'Playback was aborted.',
        2: 'The browser could not download this video. Check that the URL is reachable.',
        3: 'The video could not be decoded.',
        4: 'The URL is not a supported video source.',
      };
      setPlaybackError(reasons[code] || 'The video source could not be played.');
    }

    videoElement.addEventListener('error', handleVideoError);

    async function loadStream() {
      try {
        if (isProgressiveVideo || isNativeHls) {
          videoElement.src = video.stream_url;
          videoElement.load();
          return;
        }

        await loadWithShaka();
      } catch (error) {
        if (mounted) setPlaybackError(formatShakaError(error));
      }
    }

    loadStream();
    return () => {
      mounted = false;
      videoElement.removeEventListener('error', handleVideoError);
      videoElement.removeAttribute('src');
      videoElement.load();
      if (player) player.destroy();
    };
  }, [video.stream_url]);

  return (
    <div className="shaka-player">
      <video ref={videoRef} className="player-video" controls playsInline />
      {playbackError && <p className="player-error" role="alert">{playbackError}</p>}
    </div>
  );
}

export default ShakaPlayer;
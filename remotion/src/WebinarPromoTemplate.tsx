import React from 'react';
import {
  AbsoluteFill,
  Sequence,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring
} from 'remotion';

interface WebinarPromoProps {
  titleText: string;
  speakerName: string;
  speakerTitle: string;
  eventDate: string;
  ctaText: string;
}

export const WebinarPromoTemplate: React.FC<WebinarPromoProps> = ({
  titleText,
  speakerName,
  speakerTitle,
  eventDate,
  ctaText
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: '#1a1a2e' }}>
      {/* Scene 1: Title Card (0-90 frames / 3 seconds) */}
      <Sequence from={0} durationInFrames={90}>
        <TitleCard text={titleText} />
      </Sequence>

      {/* Scene 2: Speaker Intro (90-270 frames / 6 seconds) */}
      <Sequence from={90} durationInFrames={180}>
        <SpeakerIntro
          name={speakerName}
          title={speakerTitle}
          eventDate={eventDate}
        />
      </Sequence>

      {/* Scene 3: Call to Action (270-450 frames / 6 seconds) */}
      <Sequence from={270} durationInFrames={180}>
        <CallToAction text={ctaText} />
      </Sequence>
    </AbsoluteFill>
  );
};

const TitleCard: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = spring({
    frame,
    from: 0.8,
    to: 1,
    fps,
    config: {
      damping: 100,
      stiffness: 200,
      mass: 0.5
    }
  });

  const opacity = interpolate(frame, [0, 20], [0, 1]);

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
      }}
    >
      <h1
        style={{
          fontSize: 80,
          fontWeight: 'bold',
          color: 'white',
          textAlign: 'center',
          transform: `scale(${scale})`,
          opacity,
          fontFamily: 'Inter, sans-serif',
          textShadow: '0 4px 20px rgba(0, 0, 0, 0.3)'
        }}
      >
        {text}
      </h1>
    </AbsoluteFill>
  );
};

const SpeakerIntro: React.FC<{
  name: string;
  title: string;
  eventDate: string;
}> = ({ name, title, eventDate }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const slideUp = interpolate(frame, [0, 30], [height * 0.1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp'
  });

  const opacity = interpolate(frame, [0, 20], [0, 1]);

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        justifyContent: 'center',
        alignItems: 'center'
      }}
    >
      <div
        style={{
          transform: `translateY(${slideUp}px)`,
          opacity,
          textAlign: 'center'
        }}
      >
        <h2
          style={{
            fontSize: 60,
            fontWeight: 'bold',
            color: 'white',
            margin: 0,
            fontFamily: 'Inter, sans-serif',
            textShadow: '0 2px 10px rgba(0, 0, 0, 0.3)'
          }}
        >
          {name}
        </h2>
        <p
          style={{
            fontSize: 36,
            color: 'rgba(255, 255, 255, 0.9)',
            margin: '20px 0',
            fontFamily: 'Inter, sans-serif'
          }}
        >
          {title}
        </p>
        <p
          style={{
            fontSize: 28,
            color: 'rgba(255, 255, 255, 0.8)',
            fontFamily: 'Inter, sans-serif'
          }}
        >
          {eventDate}
        </p>
      </div>
    </AbsoluteFill>
  );
};

const CallToAction: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Pulse animation for button
  const scale = interpolate(
    frame % 30,
    [0, 15, 30],
    [1, 1.05, 1],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp'
    }
  );

  const buttonScale = spring({
    frame,
    from: 0,
    to: 1,
    fps,
    config: {
      damping: 100,
      stiffness: 200,
      mass: 0.5
    }
  });

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
        justifyContent: 'center',
        alignItems: 'center'
      }}
    >
      <div
        style={{
          backgroundColor: '#FF5722',
          color: 'white',
          padding: '30px 60px',
          borderRadius: 60,
          fontSize: 48,
          fontWeight: 'bold',
          fontFamily: 'Inter, sans-serif',
          boxShadow: '0 10px 40px rgba(255, 87, 34, 0.4)',
          transform: `scale(${buttonScale * scale})`,
          cursor: 'pointer'
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

import React from 'react';
import {
    Composition,
    Sequence,
    AbsoluteFill,
    Audio,
    Video,
    Img,
    useCurrentFrame,
    useVideoConfig,
    interpolate
} from 'remotion';
import compositionData from './data_default.json';

// Main composition component
export const WebinarPromo: React.FC = () => {
    const frame = useCurrentFrame();
    const { fps } = useVideoConfig();
    const { script, scene_assets, background_music } = compositionData;

    // Calculate if narration is playing
    const isNarrationPlaying = script.scenes.some(scene => {
        const start = scene.start_time * fps;
        const end = start + (scene.duration * fps);
        return frame >= start && frame <= end && scene_assets[scene.id]?.narration;
    });

    // Dynamic volume for background music
    const musicVolume = interpolate(
        frame,
        [0, 5],
        [0, isNarrationPlaying ? 0.2 : 0.5],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
    );

    return (
        <AbsoluteFill style={{ backgroundColor: '#000' }}>
            {/* Background music */}
            {background_music.audio_url && (
                <Audio src={background_music.audio_url} volume={musicVolume} />
            )}

            {/* Render each scene */}
            {script.scenes.map((scene, index) => {
                const startFrame = scene.start_time * fps;
                const durationFrames = scene.duration * fps;
                const assets = scene_assets[scene.id];

                return (
                    <Sequence key={scene.id} from={startFrame} durationInFrames={durationFrames}>
                        <SceneRenderer scene={scene} assets={assets} />
                    </Sequence>
                );
            })}
        </AbsoluteFill>
    );
};

// Scene renderer component
const SceneRenderer: React.FC<{ scene: any; assets: any }> = ({ scene, assets }) => {
    const frame = useCurrentFrame();
    const { width, height } = useVideoConfig();

    // Animation values
    const opacity = interpolate(frame, [0, 15], [0, 1]);
    const scale = interpolate(frame, [0, 15], [0.8, 1], {
        extrapolateRight: 'clamp'
    });

    return (
        <AbsoluteFill>
            {/* Video background if available */}
            {assets.video_clip && (
                <Video src={assets.video_clip.clip_url} />
            )}

            {/* Speaker image for speaker intro scenes */}
            {scene.visuals.type === 'speaker_intro' && assets.speaker_image && (
                <Img
                    src={assets.speaker_image.url}
                    style={{
                        position: 'absolute',
                        width: width * 0.3,
                        height: height * 0.3,
                        top: height * 0.35,
                        left: width * 0.35,
                        borderRadius: '50%',
                        objectFit: 'cover'
                    }}
                />
            )}

            {/* Text overlay */}
            {scene.visuals.text_overlay && (
                <div
                    style={{
                        position: 'absolute',
                        bottom: height * 0.1,
                        left: 0,
                        right: 0,
                        textAlign: 'center',
                        opacity,
                        transform: `scale(${scale})`,
                    }}
                >
                    <h1
                        style={{
                            fontSize: scene.visuals.type === 'title_card' ? 72 : 48,
                            fontWeight: 'bold',
                            color: '#FFFFFF',
                            textShadow: '0 4px 20px rgba(0, 0, 0, 0.8)',
                            fontFamily: 'Inter, sans-serif',
                            margin: 0,
                            padding: '0 40px',
                        }}
                    >
                        {scene.visuals.text_overlay}
                    </h1>
                </div>
            )}

            {/* Narration audio */}
            {assets.narration && (
                <Audio src={assets.narration.audio_url} volume={0.95} />
            )}

            {/* CTA button for final scene */}
            {scene.visuals.type === 'cta' && (
                <CTAButton text={scene.visuals.text_overlay} />
            )}
        </AbsoluteFill>
    );
};

// CTA Button component
const CTAButton: React.FC<{ text: string }> = ({ text }) => {
    const frame = useCurrentFrame();

    // Pulse animation
    const scale = interpolate(
        frame % 30,
        [0, 15, 30],
        [1, 1.1, 1],
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
    );

    return (
        <div
            style={{
                position: 'absolute',
                bottom: '20%',
                left: '50%',
                transform: `translateX(-50%) scale(${scale})`,
                backgroundColor: '#FF5722',
                color: '#FFFFFF',
                padding: '20px 40px',
                borderRadius: 50,
                fontSize: 32,
                fontWeight: 'bold',
                fontFamily: 'Inter, sans-serif',
                boxShadow: '0 8px 32px rgba(255, 87, 34, 0.4)',
                cursor: 'pointer'
            }}
        >
            {text}
        </div>
    );
};

// Root component with composition
export const RemotionRoot: React.FC = () => {
    return (
        <Composition
            id="WebinarPromo"
            component={WebinarPromo}
            durationInFrames={900}
            fps={30}
            width={1920}
            height={1080}
            defaultProps={compositionData}
        />
    );
};

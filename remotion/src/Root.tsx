import React from 'react';
import { Composition } from 'remotion';
import { WebinarPromoTemplate } from './WebinarPromoTemplate';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="WebinarPromoTemplate"
        component={WebinarPromoTemplate}
        durationInFrames={900} // 30 seconds at 30 fps
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          titleText: "Transform Your Business",
          speakerName: "John Doe",
          speakerTitle: "Industry Expert",
          eventDate: "December 15, 2024",
          ctaText: "Register Now"
        }}
      />
    </>
  );
};
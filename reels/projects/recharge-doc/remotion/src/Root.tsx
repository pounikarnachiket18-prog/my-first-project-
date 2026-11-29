import React from "react";
import { Composition } from "remotion";
import { Doc } from "./Doc";
import timeline from "../../timeline.json";

export const Root: React.FC = () => (
  <Composition
    id="RechargeDoc"
    component={Doc}
    durationInFrames={Math.round(timeline.duration * timeline.fps)}
    fps={timeline.fps}
    width={1080}
    height={1920}
  />
);

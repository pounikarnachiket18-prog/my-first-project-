import {Composition} from 'remotion';
import {Film} from './Film';
import {Reel} from './Reel';
import data from './data.json';
import reel from './reel.json';
export const Root = () => (
  <>
    <Composition id="OperationSindoor" component={Film} width={1080} height={1920} fps={24} durationInFrames={data.edl.total} defaultProps={{narration: true}} />
    <Composition id="ActionReel" component={Reel} width={1080} height={1920} fps={24} durationInFrames={reel.edl.total} defaultProps={{narration: true, labels: false}} />
  </>
);

import {Composition} from 'remotion';
import {Film} from './Film';
import data from './data.json';
export const Root = () => (
  <Composition id="OperationSindoor" component={Film} width={1080} height={1920} fps={24}
    durationInFrames={data.edl.total} defaultProps={{narration: true}} />
);

import { useMutation } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

type GapDetectionParams = {
  sourceId: string;
  targetId: string;
};

export const useGapDetection = () => {
  return useMutation({
    mutationFn: ({ sourceId, targetId }: GapDetectionParams) =>
      graphApi.detectGaps(sourceId, targetId),
  });
};

import { useMutation } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

export const useGapDetection = () => {
  return useMutation({
    mutationFn: (maxPairs?: number) => graphApi.detectGaps(maxPairs),
  });
};

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

export const useAddManualEdge = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      sourceId,
      targetId,
    }: {
      sourceId: string;
      targetId: string;
    }) => graphApi.addManualEdge(sourceId, targetId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["graph"] });
      qc.invalidateQueries({ queryKey: ["graph3d"] });
    },
  });
};

export const useRemoveManualEdge = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      sourceId,
      targetId,
    }: {
      sourceId: string;
      targetId: string;
    }) => graphApi.removeManualEdge(sourceId, targetId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["graph"] });
      qc.invalidateQueries({ queryKey: ["graph3d"] });
    },
  });
};

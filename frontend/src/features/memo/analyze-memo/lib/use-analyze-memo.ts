import { useMutation, useQueryClient } from "@tanstack/react-query";
import { memoApi } from "@/entities/memo/api/memo-api";

export const useAnalyzeMemo = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => memoApi.analyze(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["memos"] });
      queryClient.invalidateQueries({ queryKey: ["graph"] });
      queryClient.invalidateQueries({ queryKey: ["graph3d"] });
    },
  });
};

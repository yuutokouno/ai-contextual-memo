import { useMutation, useQueryClient } from "@tanstack/react-query";
import { memoApi } from "@/entities/memo";

export const useUpdateMemo = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      ...params
    }: {
      id: string;
      content?: string;
      folder_id?: string | null;
      color?: string | null;
    }) => memoApi.update(id, params),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["memos"] });
      queryClient.invalidateQueries({ queryKey: ["graph"] });
      queryClient.invalidateQueries({ queryKey: ["graph3d"] });
    },
  });
};

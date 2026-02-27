import { useMutation, useQueryClient } from "@tanstack/react-query";
import { tagApi } from "@/entities/tag";

export const useCreateTag = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ name, parent_id }: { name: string; parent_id?: string }) =>
      tagApi.create(name, parent_id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tags"] });
    },
  });
};

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { folderApi } from "@/entities/folder";

export const useCreateFolder = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      name,
      parent_id,
    }: {
      name: string;
      parent_id?: string;
    }) => folderApi.create(name, parent_id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["folders"] });
    },
  });
};

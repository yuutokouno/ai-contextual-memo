import { useQuery } from "@tanstack/react-query";
import { folderApi } from "@/entities/folder";

export const useFolderTree = () => {
  return useQuery({
    queryKey: ["folders", "tree"],
    queryFn: folderApi.getTree,
  });
};

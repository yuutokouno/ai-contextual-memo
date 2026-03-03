import { useQuery } from "@tanstack/react-query";
import { tagApi } from "@/entities/tag";

export const useTagTree = () => {
  return useQuery({
    queryKey: ["tags", "tree"],
    queryFn: tagApi.getTree,
  });
};

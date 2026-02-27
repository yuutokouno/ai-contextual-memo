import { useQuery } from "@tanstack/react-query";
import { tagApi } from "@/entities/tag";

export const useTagList = () => {
  return useQuery({
    queryKey: ["tags"],
    queryFn: tagApi.getAll,
  });
};

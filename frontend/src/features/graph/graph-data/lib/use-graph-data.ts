import { useQuery } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

export const useGraphData = (folderId?: string | null) => {
  return useQuery({
    queryKey: ["graph", folderId ?? null],
    queryFn: () => graphApi.getGraph(folderId),
  });
};

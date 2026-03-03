import { useQuery } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

export const useGraph3DData = (folderId?: string | null) => {
  return useQuery({
    queryKey: ["graph3d", folderId ?? null],
    queryFn: () => graphApi.getGraph3D(folderId),
  });
};

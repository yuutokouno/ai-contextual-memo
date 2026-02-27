import { useQuery } from "@tanstack/react-query";
import { graphApi } from "@/entities/graph";

type CustomAxesParams = {
  xAxis: string;
  yAxis: string;
  zAxis: string;
};

export const useCustomAxesGraph = (params: CustomAxesParams | null) => {
  return useQuery({
    queryKey: ["graph3d", "custom-axes", params],
    queryFn: () =>
      graphApi.getGraph3DCustomAxes(
        params!.xAxis,
        params!.yAxis,
        params!.zAxis,
      ),
    enabled: params !== null,
  });
};

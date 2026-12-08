import { createFileRoute, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/genres_/kadongo-kamu")({
  beforeLoad: () => {
    throw redirect({
      to: "/mix/$mixId",
      params: { mixId: "kadongo-kamu" },
      search: { page: 1 },
      statusCode: 301,
    });
  },
});

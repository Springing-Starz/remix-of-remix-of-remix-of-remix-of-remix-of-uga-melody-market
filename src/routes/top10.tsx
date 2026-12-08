import { createFileRoute, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/top10")({
  beforeLoad: () => {
    throw redirect({ to: "/", statusCode: 301 });
  },
});

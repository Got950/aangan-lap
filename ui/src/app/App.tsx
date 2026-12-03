import * as RTooltip from "@radix-ui/react-tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { NuqsAdapter } from "nuqs/adapters/react-router/v7";
import type { ComponentType } from "react";
import { createBrowserRouter, Link, Outlet, RouterProvider } from "react-router";
import { Toaster } from "sonner";
import { EmptyState, Skeleton } from "../components/ui/Feedback";
import { useUi } from "../lib/store";
import { Page, Shell } from "./Shell";

function NotFound() {
  return (
    <Page title="Not found">
      <EmptyState title="No such page." action={<Link to="/">Overview</Link>} />
    </Page>
  );
}

/** Route-level code splitting: each page chunk loads on first visit. */
const page = (load: () => Promise<Record<string, unknown>>, name: string) => async () => ({
  Component: (await load())[name] as ComponentType,
});
const docs = () => import("../features/docs/DocsPages");

export const routes = [
  {
    element: (
      <NuqsAdapter>
        <Outlet />
      </NuqsAdapter>
    ),
    children: [
      {
        path: "/",
        element: <Shell />,
        HydrateFallback: () => <Skeleton />,
        children: [
          { index: true, lazy: page(() => import("../features/overview/OverviewPage"), "OverviewPage") },
          { path: "console", lazy: page(() => import("../features/console/ConsolePage"), "ConsolePage") },
          { path: "calls", lazy: page(() => import("../features/calls/CallsPage"), "CallsPage") },
          { path: "calls/:id", lazy: page(() => import("../features/calls/CallsPage"), "CallDetailPage") },
          { path: "matrix", lazy: page(() => import("../features/matrix/MatrixPage"), "MatrixPage") },
          { path: "failures", lazy: page(docs, "FailuresPage") },
          { path: "prompt", lazy: page(docs, "PromptPage") },
          { path: "variables", lazy: page(docs, "VariablesPage") },
          { path: "retro", lazy: page(docs, "RetroPage") },
          { path: "plan", lazy: page(docs, "PlanPage") },
          { path: "settings", lazy: page(() => import("../features/settings/SettingsPage"), "SettingsPage") },
          { path: "_kit", lazy: page(() => import("../features/kit/KitPage"), "KitPage") },
          { path: "*", element: <NotFound /> },
        ],
      },
    ],
  },
];

const router = createBrowserRouter(routes);
const client = new QueryClient();

export function App() {
  const theme = useUi((s) => s.theme);
  return (
    <QueryClientProvider client={client}>
      <RTooltip.Provider>
        <RouterProvider router={router} />
        <Toaster position="bottom-center" theme={theme} toastOptions={{ className: "vc-tooltip" }} />
      </RTooltip.Provider>
    </QueryClientProvider>
  );
}

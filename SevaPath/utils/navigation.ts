import { useRouter } from "expo-router";

type RouterType = ReturnType<typeof useRouter>;

/**
 * Safe "go back" -- router.back() is a silent no-op if there's no navigation
 * history (e.g. the screen was opened via a direct deep link, or reloaded
 * directly on web), which makes back buttons look broken with no error at all.
 * Falls back to Home when there's nowhere to go back to.
 */
export function goBack(router: RouterType, fallback: string = "/(tabs)") {
  if (router.canGoBack()) {
    router.back();
  } else {
    router.replace(fallback as any);
  }
}

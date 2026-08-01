import AsyncStorage from "@react-native-async-storage/async-storage";

const CACHE_KEY = "seva:ngos:raw:v1";

/**
 * Read the raw NGO list saved from the last successful API call.
 * Returns null if nothing is cached yet (first install with no network).
 */
export async function readNGOCache(): Promise<any[] | null> {
  try {
    const raw = await AsyncStorage.getItem(CACHE_KEY);
    return raw ? (JSON.parse(raw) as any[]) : null;
  } catch {
    return null;
  }
}

/**
 * Persist the raw NGO list after a successful API call.
 * Fire-and-forget — failure is silently ignored.
 */
export async function writeNGOCache(list: any[]): Promise<void> {
  try {
    await AsyncStorage.setItem(CACHE_KEY, JSON.stringify(list));
  } catch {
    // Non-fatal: the next successful fetch will try again.
  }
}

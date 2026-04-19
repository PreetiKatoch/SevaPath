import { useRouter } from "expo-router";
import { useEffect } from "react";

// This tab redirects to the family members list screen
export default function FamilyTab() {
  const router = useRouter();

  useEffect(() => {
    // Redirect to family members list
    router.replace("/family-members");
  }, []);

  return null;
}

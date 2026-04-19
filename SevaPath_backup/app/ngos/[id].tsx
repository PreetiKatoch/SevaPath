// app/ngos/[id].tsx
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useState } from "react";
import {
  Dimensions,
  Image,
  NativeScrollEvent,
  NativeSyntheticEvent,
  ScrollView,
  StyleSheet,
  View,
} from "react-native";
import { Button, Card, Chip, Text } from "react-native-paper";

const { width } = Dimensions.get("window");
const router = useRouter();

type UpdateItem = {
  id: string;
  type: "photo" | "video";
  uri: string;
  caption: string;
  date: string;
};

type NGO = {
  id: string;
  name: string;
  cause: "gau" | "education";
  city: string;
  state: string;
  description: string;
  photos: string[];
  contact: {
    phone?: string;
    email?: string;
    address?: string;
    website?: string;
  };
  updates: UpdateItem[];
};

// Dummy data for two NGOs
const DUMMY_NGOS: NGO[] = [
  {
    id: "gau1",
    name: "GauSeva Foundation",
    cause: "gau",
    city: "Vrindavan",
    state: "Uttar Pradesh",
    description:
      "GauSeva Foundation supports abandoned and injured cows through shelters, medical care, and daily fodder. Your Daan helps provide food, treatment, and safe spaces for the cattle.",
    photos: [
      "https://placekitten.com/800/400",
      "https://placekitten.com/801/400",
      "https://placekitten.com/802/400",
    ],
    contact: {
      phone: "+91-98765-00001",
      email: "support@gauseva.org",
      address: "GauSeva Gaushala, Vrindavan, UP 281121",
      website: "https://example-gauseva.org",
    },
    updates: [
      {
        id: "u1",
        type: "photo",
        uri: "https://placekitten.com/300/200",
        caption: "New fodder shed constructed with donor support.",
        date: "12 Dec 2025",
      },
      {
        id: "u2",
        type: "photo",
        uri: "https://placekitten.com/301/200",
        caption: "Medical camp for injured and rescued cows.",
        date: "03 Dec 2025",
      },
    ],
  },
  {
    id: "edu1",
    name: "Vidya Jyoti Learning Centre",
    cause: "education",
    city: "Bengaluru",
    state: "Karnataka",
    description:
      "Vidya Jyoti provides after-school learning support, books, and digital access to children from low-income communities. Your Daan helps keep these learning centres free and accessible.",
    photos: [
      "https://placekitten.com/803/400",
      "https://placekitten.com/804/400",
    ],
    contact: {
      phone: "+91-98765-00002",
      email: "hello@vidyajyoti.org",
      address: "5th Cross, Learning Nagar, Bengaluru 560001",
      website: "https://example-vidyajyoti.org",
    },
    updates: [
      {
        id: "u3",
        type: "photo",
        uri: "https://placekitten.com/302/200",
        caption: "New batch of students receiving books and bags.",
        date: "10 Dec 2025",
      },
      {
        id: "u4",
        type: "video",
        uri: "https://placekitten.com/303/200", // placeholder thumbnail
        caption: "Short video message from students thanking donors.",
        date: "02 Dec 2025",
      },
    ],
  },
];

export default function NGODetailScreen() {
  const { id } = useLocalSearchParams<{ id?: string }>();
  const ngo = DUMMY_NGOS.find((n) => n.id === id) ?? DUMMY_NGOS[0]; // fallback

  const [activeIndex, setActiveIndex] = useState(0);

  const onScroll = (e: NativeSyntheticEvent<NativeScrollEvent>) => {
    const index = Math.round(e.nativeEvent.contentOffset.x / width);
    setActiveIndex(index);
  };

  const causeLabel = ngo.cause === "gau" ? "Gau Seva" : "Education";

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Image carousel */}
      <View style={styles.carouselWrapper}>
        <ScrollView
          horizontal
          pagingEnabled
          showsHorizontalScrollIndicator={false}
          onScroll={onScroll}
          scrollEventThrottle={16}
        >
          {ngo.photos.map((uri, idx) => (
            <Image
              key={idx.toString()}
              source={{ uri }}
              style={styles.carouselImage}
            />
          ))}
        </ScrollView>

        {/* Dots */}
        <View style={styles.dotsRow}>
          {ngo.photos.map((_, idx) => (
            <View
              key={idx.toString()}
              style={[styles.dot, idx === activeIndex && styles.dotActive]}
            />
          ))}
        </View>
      </View>

      {/* NGO main card */}
      <Card style={styles.infoCard}>
        <Card.Content>
          <View style={styles.titleRow}>
            <Text variant="titleLarge" style={styles.ngoName}>
              {ngo.name}
            </Text>
            <Chip
              compact
              style={styles.causeChip}
              textStyle={styles.causeChipText}
            >
              {causeLabel}
            </Chip>
          </View>

          <Text style={styles.locationText}>
            {ngo.city}, {ngo.state}
          </Text>

          <Text style={styles.description}>{ngo.description}</Text>
        </Card.Content>

        <Card.Actions style={styles.actionsRow}>
          {/* ✅ WORKING DONATE BUTTON */}
          <Button
            mode="contained"
            style={[styles.donateButton, { backgroundColor: "#fa820b" }]}
            onPress={() =>
              router.push(`/donate?ngoId=${ngo.id}&cause=${ngo.cause}`)
            }
          >
            Donate Now
          </Button>
          {/* <Button mode="outlined" style={styles.contactButton}>
            Contact NGO
          </Button> */}
        </Card.Actions>
      </Card>

      {/* Contact details */}
      <Card style={styles.contactCard}>
        <Card.Content>
          <Text variant="titleMedium" style={styles.sectionTitle}>
            Contact & Address
          </Text>
          {ngo.contact.address && (
            <Text style={styles.contactLine}>{ngo.contact.address}</Text>
          )}
          {ngo.contact.phone && (
            <Text style={styles.contactLine}>Phone: {ngo.contact.phone}</Text>
          )}
          {ngo.contact.email && (
            <Text style={styles.contactLine}>Email: {ngo.contact.email}</Text>
          )}
          {ngo.contact.website && (
            <Text style={styles.contactLine}>
              Website: {ngo.contact.website}
            </Text>
          )}
        </Card.Content>
      </Card>

      {/* Impact / Thank‑you gallery */}
      <Card style={styles.updatesCard}>
        <Card.Content>
          <Text variant="titleMedium" style={styles.sectionTitle}>
            How your Seva is used
          </Text>
          <Text style={styles.sectionSubtitle}>
            NGOs can upload photos or short videos here to show how your Daan is
            making a difference.
          </Text>

          {ngo.updates.map((u) => (
            <View key={u.id} style={styles.updateItem}>
              <View style={styles.updateImageWrapper}>
                <Image source={{ uri: u.uri }} style={styles.updateImage} />
                {u.type === "video" && (
                  <View style={styles.videoBadge}>
                    <Text style={styles.videoBadgeText}>Video</Text>
                  </View>
                )}
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.updateCaption}>{u.caption}</Text>
                <Text style={styles.updateDate}>{u.date}</Text>
              </View>
            </View>
          ))}
        </Card.Content>
      </Card>

      {/* Future: NGO upload area (visible to NGOs via separate interface) */}
      <View style={{ height: 24 }} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#FFFFFF",
  },
  content: {
    paddingBottom: 24,
  },
  carouselWrapper: {
    width,
    height: 220,
    backgroundColor: "#000",
  },
  carouselImage: {
    width,
    height: 220,
  },
  dotsRow: {
    position: "absolute",
    bottom: 8,
    width: "100%",
    flexDirection: "row",
    justifyContent: "center",
  },
  dot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: "rgba(255,255,255,0.4)",
    marginHorizontal: 3,
  },
  dotActive: {
    backgroundColor: "#FFEB3B",
  },
  infoCard: {
    marginTop: 12,
    marginHorizontal: 16,
    borderRadius: 16,
  },
  titleRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  ngoName: {
    fontWeight: "700",
    flex: 1,
    marginRight: 8,
  },
  causeChip: {
    backgroundColor: "#2E7D32",
  },
  causeChipText: {
    color: "#FFF",
    fontSize: 11,
  },
  locationText: {
    marginTop: 4,
    color: "#666",
    fontSize: 13,
  },
  description: {
    marginTop: 8,
    fontSize: 14,
    color: "#333",
    lineHeight: 20,
  },
  actionsRow: {
    paddingHorizontal: 16,
    paddingBottom: 12,
  },
  donateButton: {
    marginRight: 8,
    borderRadius: 20,
  },
  contactButton: {
    borderRadius: 20,
  },
  contactCard: {
    marginTop: 12,
    marginHorizontal: 16,
    borderRadius: 16,
  },
  updatesCard: {
    marginTop: 12,
    marginHorizontal: 16,
    borderRadius: 16,
  },
  sectionTitle: {
    fontWeight: "700",
  },
  sectionSubtitle: {
    marginTop: 4,
    fontSize: 13,
    color: "#555",
  },
  contactLine: {
    marginTop: 4,
    fontSize: 13,
    color: "#333",
  },
  updateItem: {
    flexDirection: "row",
    marginTop: 10,
  },
  updateImageWrapper: {
    width: 80,
    height: 60,
    borderRadius: 8,
    overflow: "hidden",
    marginRight: 10,
    backgroundColor: "#EEE",
  },
  updateImage: {
    width: "100%",
    height: "100%",
  },
  videoBadge: {
    position: "absolute",
    bottom: 4,
    right: 4,
    backgroundColor: "rgba(0,0,0,0.6)",
    paddingHorizontal: 4,
    paddingVertical: 2,
    borderRadius: 4,
  },
  videoBadgeText: {
    color: "#FFF",
    fontSize: 10,
  },
  updateCaption: {
    fontSize: 13,
    color: "#333",
  },
  updateDate: {
    marginTop: 2,
    fontSize: 11,
    color: "#777",
  },
});

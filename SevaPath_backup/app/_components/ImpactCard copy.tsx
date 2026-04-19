import React from "react";
import { Image, ImageBackground, StyleSheet, View } from "react-native";
import { Card, Text } from "react-native-paper";

const CauseBubble = ({ image, label }: { image: any; label: string }) => (
  <View style={{ alignItems: "center", width: "22%" }}>
    <View
      style={{
        width: 70,
        height: 70,
        borderRadius: 26,
        // backgroundColor: "rgba(255,255,255,0.9)",
        justifyContent: "center",
        alignItems: "center",
        marginTop: 15,
        borderColor: "rgba(102, 101, 101, 0.9)",
      }}
    >
      <Image
        source={typeof image === "string" ? { uri: image } : image}
        style={{ width: 70, height: 70, borderRadius: 27 }}
        resizeMode="cover"
      />
    </View>
    <Text
      style={{
        marginTop: 15,
        color: "#FFF",
        fontSize: 14,
        fontWeight: "500",
        textAlign: "center",
      }}
      numberOfLines={1}
    >
      {label}
    </Text>
  </View>
);

export default function ImpactCard() {
  return (
    <Card style={[styles.card, { backgroundColor: "#2E7D32", elevation: 3 }]}>
      <ImageBackground
        source={require("../../assets/images/orangeblue2.png")}
        imageStyle={{ borderRadius: 16, opacity: 0.4 }}
        style={{
          flex: 1,
          paddingHorizontal: 16,
          paddingTop: 16,
          paddingBottom: 20,
        }}
        resizeMode="cover"
      >
        <Text
          variant="titleMedium"
          style={{
            color: "#FFF",
            fontSize: 21,
            fontWeight: "700",
            marginBottom: 12,
            textAlign: "center",
          }}
        >
          "Click" to Make an Impact
        </Text>

        <View
          style={{
            flexDirection: "row",
            flexWrap: "wrap",
            justifyContent: "space-between",
            rowGap: 18,
          }}
        >
          <CauseBubble
            label="AnnaDaan"
            image={require("../../assets/images/annadaan.png")}
          />
          <CauseBubble
            label="GauSeva"
            image={require("../../assets/images/gauseva.png")}
          />
          <CauseBubble
            label="VidyaDaan"
            image={require("../../assets/images/vidyadaan.png")}
          />
          <CauseBubble
            label="VastraDaan"
            image={require("../../assets/images/vastradaan.png")}
          />
          <CauseBubble
            label="Elderly"
            image={require("../../assets/images/elderly.png")}
          />
          <CauseBubble
            label="Health"
            image={require("../../assets/images/health.png")}
          />
          <CauseBubble
            label="Disaster"
            image={require("../../assets/images/disaster.png")}
          />
          <CauseBubble
            label="Needy"
            image={require("../../assets/images/needy2.png")}
          />
        </View>
      </ImageBackground>
    </Card>
  );
}

const styles = StyleSheet.create({
  card: {
    height: "100%",
    borderRadius: 16,
  },
});

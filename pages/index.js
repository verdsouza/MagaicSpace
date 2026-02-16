import Head from "next/head";
import Header from "../components/Header";
import Hero from "../components/Hero";
import Features from "../components/Features";
import EmbedApp from "../components/EmbedApp";
import CTASection from "../components/CTASection";
import Footer from "../components/Footer";

// Add these components directly in the same file
const HowItWorks = () => (
  <section style={{ padding: "80px 0", background: "white" }}>
    <div className="container">
      <h2
        style={{
          textAlign: "center",
          fontSize: "2.5rem",
          marginBottom: "3rem",
        }}
      >
        How to Enhance Your Media in 3 Simple Steps
      </h2>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
          gap: "2rem",
        }}
      >
        <div style={{ textAlign: "center", padding: "2rem" }}>
          <div style={{ fontSize: "3rem", marginBottom: "1rem" }}>📤</div>
          <h3 style={{ marginBottom: "1rem", color: "#1e293b" }}>
            1. Upload Your Media
          </h3>
          <p style={{ color: "#64748b" }}>
            Upload images or videos directly from your device, or use URL
            processing for online images.
          </p>
        </div>
        <div style={{ textAlign: "center", padding: "2rem" }}>
          <div style={{ fontSize: "3rem", marginBottom: "1rem" }}>⚡</div>
          <h3 style={{ marginBottom: "1rem", color: "#1e293b" }}>
            2. AI Processing
          </h3>
          <p style={{ color: "#64748b" }}>
            Our AI algorithms enhance your media with professional filters and
            GPU acceleration.
          </p>
        </div>
        <div style={{ textAlign: "center", padding: "2rem" }}>
          <div style={{ fontSize: "3rem", marginBottom: "1rem" }}>💾</div>
          <h3 style={{ marginBottom: "1rem", color: "#1e293b" }}>
            3. Download Results
          </h3>
          <p style={{ color: "#64748b" }}>
            Download your enhanced media in high quality with multiple format
            options.
          </p>
        </div>
      </div>
    </div>
  </section>
);

const Benefits = () => (
  <section style={{ padding: "80px 0", background: "#f8fafc" }}>
    <div className="container">
      <h2
        style={{
          textAlign: "center",
          fontSize: "2.5rem",
          marginBottom: "3rem",
        }}
      >
        Why Choose MagaicSpace Media Processor Pro?
      </h2>
      <div style={{ maxWidth: "800px", margin: "0 auto" }}>
        <div style={{ marginBottom: "2rem" }}>
          <h3 style={{ color: "#1e293b", marginBottom: "1rem" }}>
            🎯 AI-Powered Enhancement
          </h3>
          <p>
            Leverage advanced artificial intelligence to automatically enhance
            your images and videos with professional-grade filters and
            adjustments.
          </p>
        </div>
        <div style={{ marginBottom: "2rem" }}>
          <h3 style={{ color: "#1e293b", marginBottom: "1rem" }}>
            ⚡ Lightning Fast Processing
          </h3>
          <p>
            GPU acceleration ensures your media is processed quickly, even for
            large files and 4K resolution videos.
          </p>
        </div>
        <div style={{ marginBottom: "2rem" }}>
          <h3 style={{ color: "#1e293b", marginBottom: "1rem" }}>
            🔒 Privacy First
          </h3>
          <p>
            Your files are processed securely and never stored on our servers.
            Complete privacy protection guaranteed.
          </p>
        </div>
        <div style={{ marginBottom: "2rem" }}>
          <h3 style={{ color: "#1e293b", marginBottom: "1rem" }}>
            💼 Professional Results
          </h3>
          <p>
            Get studio-quality results without expensive software or technical
            expertise. Perfect for content creators, photographers, and social
            media managers.
          </p>
        </div>
      </div>
    </div>
  </section>
);

const FAQ = () => {
  const faqs = [
    {
      question: "What file formats does MagaicSpace support?",
      answer:
        "We support all major image formats (JPEG, PNG, WebP, BMP, TIFF) and video formats (MP4, MOV, AVI, MKV) with high-quality processing.",
    },
    {
      question: "Is there a file size limit?",
      answer:
        "We can process large files up to 4K resolution. For optimal performance, we recommend files under 500MB for videos and 50MB for images.",
    },
    {
      question: "How long does processing take?",
      answer:
        "Processing time depends on file size and complexity. Images typically take seconds, while videos may take minutes depending on length and resolution.",
    },
    {
      question: "Do you store my uploaded files?",
      answer:
        "No, we process files temporarily during your session and automatically delete them after processing. Your privacy is our priority.",
    },
    {
      question: "Can I process multiple files at once?",
      answer:
        "Yes! Our batch processing feature allows you to upload and process multiple images or videos simultaneously.",
    },
    {
      question: "Is this service completely free?",
      answer:
        "Yes, MagaicSpace Media Processor Pro is completely free to use with no hidden costs or watermarks on your processed files.",
    },
  ];

  return (
    <section style={{ padding: "80px 0", background: "white" }}>
      <div className="container">
        <h2
          style={{
            textAlign: "center",
            fontSize: "2.5rem",
            marginBottom: "3rem",
          }}
        >
          Frequently Asked Questions
        </h2>
        <div style={{ maxWidth: "800px", margin: "0 auto" }}>
          {faqs.map((faq, index) => (
            <div
              key={index}
              style={{
                marginBottom: "1.5rem",
                border: "1px solid #e2e8f0",
                borderRadius: "8px",
                overflow: "hidden",
              }}
            >
              <h3
                style={{
                  padding: "1.5rem",
                  margin: 0,
                  background: "#f8fafc",
                  color: "#1e293b",
                  fontSize: "1.1rem",
                  fontWeight: "600",
                }}
              >
                {faq.question}
              </h3>
              <p
                style={{
                  padding: "1.5rem",
                  margin: 0,
                  color: "#64748b",
                  lineHeight: "1.6",
                }}
              >
                {faq.answer}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default function Home() {
  return (
    <>
      <Head>
        <title>
          MagaicSpace Media Processor Pro - Image & Video Enhancement
        </title>
        <meta
          name="description"
          content="Professional media processing tool with AI filters. Enhance images and videos with GPU acceleration. Free online media processor with batch processing capabilities."
        />
        <meta
          name="keywords"
          content="media processor, image enhancement, video processing, AI filters, photo editor, video editor, online media tool, batch processing, GPU acceleration"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
        <meta name="google-adsense-account" content="ca-pub-4001840989688456" />
        <meta
          property="og:title"
          content="MagaicSpace Media Processor Pro - Image & Video Enhancement"
        />
        <meta
          property="og:description"
          content="Professional media processing tool with AI filters. Enhance images and videos with GPU acceleration."
        />
        <meta property="og:type" content="website" />
        <meta property="og:url" content="https://magaicspace.vercel.app" />
        <meta
          property="og:image"
          content="https://magaicspace.vercel.app/og-image.jpg"
        />

        {/* Twitter Card */}
        <meta name="twitter:card" content="summary_large_image" />
        <meta name="twitter:title" content="MagaicSpace Media Processor Pro" />
        <meta
          name="twitter:description"
          content="Free online media processor. Enhance images and videos with AI filters, batch processing, and GPU acceleration."
        />
        <meta
          name="twitter:image"
          content="https://magaicspace.vercel.app/og-image.jpg"
        />
        <meta
          name="twitter:image:alt"
          content="MagaicSpace Media Processor Pro - Image & Video Enhancement Tool"
        />
        <meta name="twitter:site" content="@magaicspace" />
        <meta name="twitter:creator" content="@magaicspace" />

        <link rel="canonical" href="https://magaicspace.vercel.app" />

        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "SoftwareApplication",
              name: "MagaicSpace Media Processor Pro",
              applicationCategory: "MultimediaApplication",
              operatingSystem: "Web Browser",
              description:
                "Professional media processing tool with AI filters for image and video enhancement",
              offers: {
                "@type": "Offer",
                price: "0",
                priceCurrency: "USD",
              },
              author: {
                "@type": "Organization",
                name: "MagaicSpace Media Processor Pro",
              },
            }),
          }}
        />
      </Head>

      <Header />
      <Hero />
      <Features />
      <HowItWorks />
      <Benefits />
      <EmbedApp />
      <FAQ />
      <CTASection />
      <Footer />
    </>
  );
}

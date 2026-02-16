export default function Features() {
  const features = [
    {
      title: "AI-Powered Filters",
      description: "8 professional filters including cinematic, vintage, modern, and 3D pop-out effects",
      icon: "🎨"
    },
    {
      title: "Batch Processing",
      description: "Process multiple images and videos simultaneously with optimized performance",
      icon: "📚"
    },
    {
      title: "GPU Acceleration",
      description: "Leverage your GPU for faster processing with CUDA support",
      icon: "⚡"
    },
    {
      title: "Multiple Formats",
      description: "Support for all major image and video formats with quality preservation",
      icon: "📁"
    },
    {
      title: "4K Resolution",
      description: "Process media up to 4K resolution with professional quality output",
      icon: "🖼️"
    },
    {
      title: "URL Processing",
      description: "Direct URL processing for images without downloading files first",
      icon: "🔗"
    }
  ]

  return (
    <section id="features" className="features">
      <div className="container">
        <h2 style={{textAlign: 'center', fontSize: '2.5rem', marginBottom: '1rem'}}>Powerful Features</h2>
        <p style={{textAlign: 'center', fontSize: '1.2rem', color: '#64748b'}}>
          Everything you need for professional media processing
        </p>
        
        <div className="feature-grid">
          {features.map((feature, index) => (
            <div key={index} className="feature-card">
              <div style={{fontSize: '3rem', marginBottom: '1rem'}}>{feature.icon}</div>
              <h3 style={{marginBottom: '1rem', color: '#1e293b'}}>{feature.title}</h3>
              <p style={{color: '#64748b'}}>{feature.description}</p>
            </div>
          ))}
        </div>

        {/* Ad Space */}
        <div className="ad-container">
          <ins className="adsbygoogle"
            style={{display: 'block'}}
            data-ad-client="ca-pub-4001840989688456"
            data-ad-slot="0987654321"
            data-ad-format="auto"
            data-full-width-responsive="true"></ins>
        </div>
      </div>
    </section>
  )
}
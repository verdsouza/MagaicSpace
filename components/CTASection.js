export default function CTASection() {
  return (
    <section className="cta-section">
      <div className="container">
        <h2 style={{fontSize: '2.5rem', marginBottom: '1rem'}}>Ready to Enhance Your Media?</h2>
        <p style={{fontSize: '1.2rem', marginBottom: '2rem', opacity: '0.9'}}>
          Join thousands of users who trust MagaicSpace Media Processor Pro for their media enhancement needs
        </p>
        <a href="#app" className="cta-button">Start Processing Now</a>
        
        {/* Ad Space */}
        <div className="ad-container" style={{background: 'transparent', marginTop: '3rem'}}>
          <ins className="adsbygoogle"
            style={{display: 'block'}}
            data-ad-client="ca-pub-4001840989688456"
            data-ad-slot="6677889900"
            data-ad-format="auto"
            data-full-width-responsive="true"></ins>
        </div>
      </div>
    </section>
  )
}
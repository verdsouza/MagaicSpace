export default function HowItWorks() {
  return (
    <section className="how-it-works" style={{padding: '80px 0', background: '#fff'}}>
      <div className="container">
        <h2 style={{textAlign: 'center', fontSize: '2.5rem', marginBottom: '3rem'}}>How Media Processor Pro Works</h2>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '2rem'}}>
          <div style={{textAlign: 'center', padding: '2rem'}}>
            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>1</div>
            <h3 style={{marginBottom: '1rem', color: '#1e293b'}}>Upload Your Media</h3>
            <p style={{color: '#64748b'}}>Upload images or videos directly from your device or provide a URL for images.</p>
          </div>
          <div style={{textAlign: 'center', padding: '2rem'}}>
            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>2</div>
            <h3 style={{marginBottom: '1rem', color: '#1e293b'}}>Choose Your Filter</h3>
            <p style={{color: '#64748b'}}>Select from 8 AI-powered filters to enhance your media.</p>
          </div>
          <div style={{textAlign: 'center', padding: '2rem'}}>
            <div style={{fontSize: '3rem', marginBottom: '1rem'}}>3</div>
            <h3 style={{marginBottom: '1rem', color: '#1e293b'}}>Process and Download</h3>
            <p style={{color: '#64748b'}}>Let our AI process your media and download the enhanced version.</p>
          </div>
        </div>//////////////////////
      </div>
    </section>
  )
}
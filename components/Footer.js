import Link from 'next/link'

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div style={{marginBottom: '2rem'}}>
          <h3 style={{marginBottom: '1rem'}}> MagaicSpace Media Processor Pro</h3>
          <p>Professional MagaicSpace media processing tool for images and videos</p>
        </div>
        
        <div style={{borderTop: '1px solid #334155', paddingTop: '2rem'}}>
          <p>&copy; 2025 MagaicSpace Media Processor Pro. All rights reserved.</p>
          <div style={{marginTop: '1rem', display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap'}}>
            <Link href="/privacy" style={{color: 'white', textDecoration: 'none'}}>Privacy Policy</Link>
            <Link href="/terms" style={{color: 'white', textDecoration: 'none'}}>Terms of Service</Link>
            <a href="#app" style={{color: 'white', textDecoration: 'none'}}>Try App</a>
            <a href="#features" style={{color: 'white', textDecoration: 'none'}}>Features</a>
          </div>
        </div>
      </div>
    </footer>
  )
}
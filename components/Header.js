import Link from 'next/link'

export default function Header() {
  return (
    <header className="header">
      <div className="container">
        <nav className="nav">
          <Link href="/" className="logo" style={{textDecoration: 'none'}}>
           MagaicSpace Media Processor Pro
          </Link>
          <div style={{display: 'flex', gap: '1.5rem', alignItems: 'center'}}>
            <Link href="/#features" style={{color: '#333', textDecoration: 'none', fontWeight: '500'}}>
              Features
            </Link>
            <Link href="/#app" style={{color: '#333', textDecoration: 'none', fontWeight: '500'}}>
              Try Now
            </Link>
            <Link href="/privacy" style={{color: '#333', textDecoration: 'none', fontWeight: '500'}}>
              Privacy
            </Link>
            <Link href="/terms" style={{color: '#333', textDecoration: 'none', fontWeight: '500'}}>
              Terms
            </Link>
          </div>
        </nav>
      </div>
    </header>
  )
}
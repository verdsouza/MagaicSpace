export default function FAQ() {
  const faqs = [
    {
      question: "What file formats does Media Processor Pro support?",
      answer: "We support all major image formats (JPEG, PNG, WebP, BMP, TIFF) and video formats (MP4, MOV, AVI, MKV) with high-quality processing."
    },
    {
      question: "Is there a file size limit?",
      answer: "We can process large files up to 4K resolution. For optimal performance, we recommend files under 500MB for videos and 50MB for images."
    },
    {
      question: "How long does processing take?",
      answer: "Processing time depends on file size and complexity. Images typically take seconds, while videos may take minutes depending on length and resolution."
    },
    {
      question: "Do you store my uploaded files?",
      answer: "No, we process files temporarily during your session and automatically delete them after processing. Your privacy is our priority."
    },
    {
      question: "Can I process multiple files at once?",
      answer: "Yes! Our batch processing feature allows you to upload and process multiple images or videos simultaneously."
    },
    {
      question: "Is this service completely free?",
      answer: "Yes, Media Processor Pro is completely free to use with no hidden costs or watermarks on your processed files."
    }
  ];

  return (
    <section style={{padding: '80px 0', background: 'white'}}>
      <div className="container">
        <h2 style={{textAlign: 'center', fontSize: '2.5rem', marginBottom: '3rem'}}>
          Frequently Asked Questions
        </h2>
        <div style={{maxWidth: '800px', margin: '0 auto'}}>
          {faqs.map((faq, index) => (
            <div key={index} style={{
              marginBottom: '1.5rem',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              overflow: 'hidden'
            }}>
              <h3 style={{
                padding: '1.5rem',
                margin: 0,
                background: '#f8fafc',
                color: '#1e293b',
                fontSize: '1.1rem',
                fontWeight: '600'
              }}>
                {faq.question}
              </h3>
              <p style={{
                padding: '1.5rem',
                margin: 0,
                color: '#64748b',
                lineHeight: '1.6'
              }}>
                {faq.answer}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
import { motion } from 'framer-motion'

export default function SimplePage({ title, kicker, children }) {
  return (
    <div className="page">
      <motion.div className="page-heading" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
        <div>
          <p className="eyebrow">{kicker}</p>
          <h1>{title}</h1>
        </div>
      </motion.div>
      <section className="panel">{children}</section>
    </div>
  )
}

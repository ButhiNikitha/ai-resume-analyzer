import '../../styles/components.css'

function Button({
  children,
  variant = 'primary',
  type = 'button',
  className = '',
  href,
  ...props
}) {
  const classes = `btn btn-${variant} ${className}`.trim()

  if (href) {
    return (
      <a href={href} className={classes} {...props}>
        {children}
      </a>
    )
  }

  return (
    <button type={type} className={classes} {...props}>
      {children}
    </button>
  )
}

export default Button

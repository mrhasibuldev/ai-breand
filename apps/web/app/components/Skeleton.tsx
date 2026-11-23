/**
 * Skeleton Component
 *
 * YouTube-style gray skeleton with shimmer animation
 * Use as loading placeholder for existing loading states
 */

export default function Skeleton({
  className = '',
  variant = 'default',
}: {
  className?: string;
  variant?: 'default' | 'circle' | 'text';
}) {
  const variantClasses = {
    default: 'rounded-md',
    circle: 'rounded-full',
    text: 'rounded-sm h-4',
  };

  return (
    <div
      className={`skeleton-shimmer ${variantClasses[variant]} ${className}`}
      role="status"
      aria-label="Loading"
    />
  );
}

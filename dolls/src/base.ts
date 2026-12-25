export const getBase = () => (window as unknown as { DRY_BASE?: string }).DRY_BASE ?? './';

import { useOutletContext } from 'react-router-dom'

export interface ShellContext {
  /** Reload the conversation list in the sidebar. */
  refreshChats: () => void
}

export const useShell = () => useOutletContext<ShellContext>()

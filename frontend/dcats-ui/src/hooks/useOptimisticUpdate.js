import { useCallback, useState, useRef, useEffect } from 'react';

/**
 * Custom hook for optimistic UI updates
 * Provides immediate UI feedback while API calls are pending
 * 
 * FIXED: Now uses useState instead of useOptimistic to prevent infinite loops
 * when initialState changes frequently.
 * 
 * Example:
 * const [cases, updateCase] = useOptimisticUpdate(initialCases);
 * 
 * // Usage:
 * await updateCase(
 *   () => api.updateCase(id, data),
 *   { type: 'PATCH', id, payload: data }
 * );
 */
export const useOptimisticUpdate = (initialState) => {
  const [optimisticState, setOptimisticState] = useState(initialState);
  const previousInitialRef = useRef(initialState);
  
  // Sync with external state changes, but only when initialState actually changes
  useEffect(() => {
    // Use JSON comparison to detect actual changes, not just reference changes
    const prevJSON = JSON.stringify(previousInitialRef.current);
    const currentJSON = JSON.stringify(initialState);
    
    if (prevJSON !== currentJSON) {
      previousInitialRef.current = initialState;
      setOptimisticState(initialState);
    }
  }, [initialState]);

  const optimisticUpdate = useCallback((updateFn, action) => {
    // Immediately update UI
    setOptimisticState(state => {
      switch (action.type) {
        case 'UPDATE':
          return action.payload;
        case 'ADD':
          return Array.isArray(state) ? [...state, action.payload] : state;
        case 'REMOVE':
          return Array.isArray(state) 
            ? state.filter(item => (item.id || item._id) !== action.id)
            : state;
        case 'PATCH':
          if (Array.isArray(state)) {
            return state.map(item =>
              (item.id || item._id) === action.id
                ? { ...item, ...action.payload }
                : item
            );
          }
          return { ...state, ...action.payload };
        default:
          return state;
      }
    });
    
    // Execute API call
    return updateFn().catch((error) => {
      // API error - revert to initial state
      setOptimisticState(previousInitialRef.current);
      throw error;
    });
  }, []);

  return [optimisticState, optimisticUpdate, false];
};

/**
 * Advanced hook for list-based optimistic updates
 * Handles add, update, delete operations with immediate UI feedback
 * 
 * FIXED: Now uses useState with stable reference tracking to prevent infinite loops
 * 
 * Example:
 * const { list, addItem, updateItem, removeItem } = useOptimisticList(initialCases);
 * 
 * // Add item
 * await addItem(
 *   () => api.createCase(newCase),
 *   { id: tempId, ...newCase }
 * );
 * 
 * // Update item
 * await updateItem(
 *   () => api.updateCase(caseId, { status: 'Closed' }),
 *   caseId,
 *   { status: 'Closed' }
 * );
 * 
 * // Remove item
 * await removeItem(
 *   () => api.deleteCase(caseId),
 *   caseId
 * );
 */
export const useOptimisticList = (initialList) => {
  const [optimisticList, setOptimisticList] = useState(initialList || []);
  const previousListRef = useRef(initialList);
  
  // Sync with external state changes using deep comparison
  useEffect(() => {
    const prevJSON = JSON.stringify(previousListRef.current);
    const currentJSON = JSON.stringify(initialList);
    
    if (prevJSON !== currentJSON) {
      previousListRef.current = initialList;
      setOptimisticList(initialList || []);
    }
  }, [initialList]);

  const addItem = useCallback((asyncFn, newItem) => {
    setOptimisticList(list => [...list, newItem]);
    return asyncFn().catch((error) => {
      // Revert on error
      setOptimisticList(previousListRef.current || []);
      throw error;
    });
  }, []);

  const updateItem = useCallback((asyncFn, itemId, updates) => {
    setOptimisticList(list => 
      list.map(item =>
        (item.id || item._id) === itemId
          ? { ...item, ...updates }
          : item
      )
    );
    return asyncFn().catch((error) => {
      // Revert on error
      setOptimisticList(previousListRef.current || []);
      throw error;
    });
  }, []);

  const removeItem = useCallback((asyncFn, itemId) => {
    setOptimisticList(list => 
      list.filter(item => (item.id || item._id) !== itemId)
    );
    return asyncFn().catch((error) => {
      // Revert on error
      setOptimisticList(previousListRef.current || []);
      throw error;
    });
  }, []);

  return {
    list: optimisticList,
    addItem,
    updateItem,
    removeItem
  };
};

/**
 * Hook for optimistic form submissions
 * Handles form state and API calls with immediate feedback
 * 
 * Example:
 * const { formState, setFormState, submitForm, isPending } = useOptimisticForm(
 *   { email: '', name: '' },
 *   () => toast.success('User updated!')
 * );
 * 
 * // Handle submit
 * await submitForm(() => api.updateUser(formState));
 */
export const useOptimisticForm = (initialFormState, onSuccess) => {
  const [isPending, setIsPending] = useState(false);
  const [formState, setFormState] = useState(initialFormState);
  const initialFormRef = useRef(initialFormState);
  
  // Update ref when initialFormState changes
  useEffect(() => {
    initialFormRef.current = initialFormState;
  }, [initialFormState]);

  const submitForm = useCallback(async (asyncFn) => {
    setIsPending(true);
    try {
      await asyncFn();
      setFormState(initialFormRef.current);
      onSuccess?.();
    } catch (error) {
      throw error;
    } finally {
      setIsPending(false);
    }
  }, [onSuccess]);

  return {
    formState,
    setFormState,
    submitForm,
    isPending
  };
};

/**
 * Hook for optimistic status toggles (e.g., approve/reject buttons)
 * Perfect for quick action buttons that need immediate feedback
 * 
 * FIXED: Now uses useState instead of useOptimistic to prevent infinite loops
 * 
 * Example:
 * const { toggleStatus, isLoading } = useOptimisticToggle(
 *   { status: 'pending' },
 *   async (val) => api.updateStatus(val)
 * );
 * 
 * // Toggle and call API
 * await toggleStatus('approved');
 */
export const useOptimisticToggle = (initialValue, apiCall) => {
  const [value, setValue] = useState(initialValue);
  const [isLoading, setIsLoading] = useState(false);
  const initialValueRef = useRef(initialValue);
  
  // Sync with external changes
  useEffect(() => {
    const prevJSON = JSON.stringify(initialValueRef.current);
    const currentJSON = JSON.stringify(initialValue);
    
    if (prevJSON !== currentJSON) {
      initialValueRef.current = initialValue;
      setValue(initialValue);
    }
  }, [initialValue]);

  const toggleStatus = useCallback(async (newValue) => {
    const previousValue = value;
    setIsLoading(true);
    setValue(newValue);
    try {
      await apiCall(newValue);
    } catch (error) {
      // Revert on error
      setValue(previousValue);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [value, apiCall]);

  return {
    value,
    toggleStatus,
    isLoading
  };
};
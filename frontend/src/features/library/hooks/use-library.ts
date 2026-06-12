"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  createFolder,
  createSavedText,
  deleteFolder,
  deleteSavedText,
  getFolders,
  getSavedText,
  getSavedTexts,
} from "@/features/library/api/library-client";
import type {
  CreateFolderPayload,
  CreateSavedTextPayload,
  DeleteFolderMode,
} from "@/features/library/types";
import { queryKeys } from "@/lib/query/query-keys";

export function useSavedTexts(folderId?: string) {
  return useQuery({
    queryKey: [...queryKeys.library, "texts", folderId ?? "all"],
    queryFn: () => getSavedTexts(folderId),
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useSavedText(textId: string) {
  return useQuery({
    queryKey: [...queryKeys.library, "text", textId],
    queryFn: () => getSavedText(textId),
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useFolders() {
  return useQuery({
    queryKey: [...queryKeys.library, "folders"],
    queryFn: getFolders,
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useCreateSavedText() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: CreateSavedTextPayload) => createSavedText(payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: [...queryKeys.library, "texts"] });
      await queryClient.invalidateQueries({ queryKey: [...queryKeys.library, "folders"] });
    },
  });
}

export function useCreateFolder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: CreateFolderPayload) => createFolder(payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: [...queryKeys.library, "folders"] });
    },
  });
}

export function useDeleteSavedText() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (textId: string) => deleteSavedText(textId),
    onSuccess: async (_response, textId) => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.library });
      await queryClient.removeQueries({ queryKey: [...queryKeys.library, "text", textId] });
    },
  });
}

export function useDeleteFolder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ folderId, mode }: { folderId: string; mode: DeleteFolderMode }) =>
      deleteFolder(folderId, mode),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.library });
    },
  });
}

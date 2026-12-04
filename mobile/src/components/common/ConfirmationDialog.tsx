import React from 'react';
import {View, Text, TouchableOpacity, Modal, StyleSheet} from 'react-native';
import {Colors, FontSize, Spacing, BorderRadius} from '../../theme';

interface Props {
  visible: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  destructive?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export function ConfirmationDialog({
  visible, title, message,
  confirmLabel = 'Confirm', cancelLabel = 'Cancel',
  destructive = false,
  onConfirm, onCancel,
}: Props) {
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onCancel}>
      <View style={styles.overlay}>
        <View style={styles.dialog}>
          <Text style={styles.title}>{title}</Text>
          <Text style={styles.message}>{message}</Text>
          <View style={styles.buttons}>
            <TouchableOpacity style={styles.cancelBtn} onPress={onCancel}>
              <Text style={styles.cancelText}>{cancelLabel}</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.confirmBtn, destructive && styles.destructiveBtn]}
              onPress={onConfirm}>
              <Text style={[styles.confirmText, destructive && styles.destructiveText]}>{confirmLabel}</Text>
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: {flex: 1, backgroundColor: 'rgba(0,0,0,0.75)', alignItems: 'center', justifyContent: 'center', padding: Spacing.lg},
  dialog: {backgroundColor: Colors.bgSecondary, borderRadius: BorderRadius.xl, padding: Spacing.lg, borderWidth: 1, borderColor: Colors.borderSubtle, width: '100%', maxWidth: 360},
  title: {color: Colors.textPrimary, fontSize: FontSize.lg, fontWeight: '800', marginBottom: Spacing.sm},
  message: {color: Colors.textSecondary, fontSize: FontSize.md, lineHeight: 22, marginBottom: Spacing.xl},
  buttons: {flexDirection: 'row', gap: Spacing.sm},
  cancelBtn: {flex: 1, padding: Spacing.md, borderRadius: BorderRadius.md, borderWidth: 1, borderColor: Colors.borderSubtle, alignItems: 'center'},
  cancelText: {color: Colors.textSecondary, fontSize: FontSize.md, fontWeight: '700'},
  confirmBtn: {flex: 1, padding: Spacing.md, borderRadius: BorderRadius.md, backgroundColor: Colors.accentCrimson, alignItems: 'center'},
  confirmText: {color: Colors.textPrimary, fontSize: FontSize.md, fontWeight: '700'},
  destructiveBtn: {backgroundColor: Colors.statusRejected},
  destructiveText: {color: Colors.textPrimary},
});

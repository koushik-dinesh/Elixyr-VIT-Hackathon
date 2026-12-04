import React from 'react';
import {G, Circle, Line, Rect, Text, Defs, Marker, Path} from 'react-native-svg';
import {Annotation} from '../../types/annotations';

interface Props {
  annotation: Annotation;
  containerWidth: number;
  containerHeight: number;
  selected: boolean;
  onPress: (id: string) => void;
}

export function AnnotationPointer({annotation, containerWidth, containerHeight, selected, onPress}: Props) {
  const ox = annotation.origin.x * containerWidth;
  const oy = annotation.origin.y * containerHeight;
  const color = selected ? '#FFFFFF' : annotation.color;
  const strokeWidth = selected ? 3 : 2;
  const opacity = annotation.validation_status === 'disputed' ? 0.5 : 1;

  const handlePress = () => onPress(annotation.id);

  switch (annotation.pointer_type) {
    case 'circle': {
      const r = (annotation.radius ?? 0.05) * Math.min(containerWidth, containerHeight);
      return (
        <G opacity={opacity} onPress={handlePress}>
          <Circle cx={ox} cy={oy} r={r} fill="transparent" stroke={color} strokeWidth={strokeWidth} strokeDasharray={selected ? undefined : '0'} />
          {selected && <Circle cx={ox} cy={oy} r={r + 4} fill="transparent" stroke={color} strokeWidth={1} opacity={0.4} />}
        </G>
      );
    }

    case 'arrow': {
      if (!annotation.target) return null;
      const tx = annotation.target.x * containerWidth;
      const ty = annotation.target.y * containerHeight;
      const dx = tx - ox;
      const dy = ty - oy;
      const len = Math.sqrt(dx * dx + dy * dy);
      const ux = dx / len;
      const uy = dy / len;
      const headLen = 14;
      const angle = Math.PI / 6;
      const ax1 = tx - headLen * Math.cos(Math.atan2(dy, dx) - angle);
      const ay1 = ty - headLen * Math.sin(Math.atan2(dy, dx) - angle);
      const ax2 = tx - headLen * Math.cos(Math.atan2(dy, dx) + angle);
      const ay2 = ty - headLen * Math.sin(Math.atan2(dy, dx) + angle);
      return (
        <G opacity={opacity} onPress={handlePress}>
          <Line x1={ox} y1={oy} x2={tx} y2={ty} stroke={color} strokeWidth={strokeWidth} />
          <Path d={`M ${ax1} ${ay1} L ${tx} ${ty} L ${ax2} ${ay2}`} stroke={color} strokeWidth={strokeWidth} fill="transparent" />
        </G>
      );
    }

    case 'region': {
      if (!annotation.target) return null;
      const x2 = annotation.target.x * containerWidth;
      const y2 = annotation.target.y * containerHeight;
      const x = Math.min(ox, x2);
      const y = Math.min(oy, y2);
      const w = Math.abs(x2 - ox);
      const h = Math.abs(y2 - oy);
      return (
        <G opacity={opacity} onPress={handlePress}>
          <Rect x={x} y={y} width={w} height={h} fill={color + '22'} stroke={color} strokeWidth={strokeWidth} rx={4} />
        </G>
      );
    }

    case 'numbered_marker': {
      const num = annotation.number ?? 1;
      return (
        <G opacity={opacity} onPress={handlePress}>
          <Circle cx={ox} cy={oy} r={14} fill={color} />
          <Text x={ox} y={oy + 5} textAnchor="middle" fill="#000000" fontSize={12} fontWeight="bold">{num}</Text>
        </G>
      );
    }

    case 'label': {
      const label = annotation.label ?? '';
      const w = label.length * 7 + 16;
      return (
        <G opacity={opacity} onPress={handlePress}>
          <Rect x={ox - w / 2} y={oy - 12} width={w} height={22} rx={4} fill={color + 'DD'} />
          <Text x={ox} y={oy + 4} textAnchor="middle" fill="#FFFFFF" fontSize={11} fontWeight="bold">{label}</Text>
        </G>
      );
    }

    default:
      return null;
  }
}

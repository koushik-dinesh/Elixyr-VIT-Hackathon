module.exports = {
  presets: [
    ['module:@react-native/babel-preset'],
    'nativewind/babel',
  ],
  plugins: [
    // react-native-reanimated/plugin is required by nativewind/react-native-css-interop.
    // Must be listed last.
    'react-native-reanimated/plugin',
  ],
};

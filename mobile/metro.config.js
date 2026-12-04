const {getDefaultConfig, mergeConfig} = require('@react-native/metro-config');
const path = require('path');

/**
 * Metro configuration
 * https://reactnative.dev/docs/metro
 *
 * resolveRequest stubs the ReactNative shim that react-native-reanimated
 * still looks for but was removed in RN 0.74+. The shim is only hit via
 * a dynamic require fallback; returning an empty module is safe here.
 */
const config = {
  resolver: {
    resolveRequest: (context, moduleName, platform) => {
      if (moduleName === 'react-native/Libraries/Renderer/shims/ReactNative') {
        return {
          filePath: path.resolve(__dirname, 'src/stubs/ReactNativeShim.js'),
          type: 'sourceFile',
        };
      }
      return context.resolveRequest(context, moduleName, platform);
    },
  },
};

module.exports = mergeConfig(getDefaultConfig(__dirname), config);

export default {
  plugins: {
    'postcss-pxtorem': {
      rootValue: 37.5, // 设计稿宽度/20，适配更多设备
      propList: ['*'], // 所有属性转 rem
      selectorBlackList: ['van-'], // 排除 Vant 组件（Vant 已适配）
      minPixelValue: 1, // 小于 1px 不转换
    },
  },
};
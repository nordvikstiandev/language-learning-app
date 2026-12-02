export type KanaScript = "hiragana" | "katakana"

export type KanaGroup = "main" | "dakuten" | "combination"

export type Kana = {
  char: string
  group: KanaGroup
  // Every accepted spelling. The first one is shown as the correct answer.
  romaji: string[]
}

export const KANA_GROUPS: { id: KanaGroup; label: string }[] = [
  { id: "main", label: "Main kana" },
  { id: "dakuten", label: "Dakuten" },
  { id: "combination", label: "Combination" },
]

// [hiragana, katakana, ...accepted romaji]
// Hiragana and katakana share the same sounds, so both are built from one table
type Row = [hiragana: string, katakana: string, ...romaji: string[]]

const MAIN: Row[] = [
  ["あ", "ア", "a"], ["い", "イ", "i"], ["う", "ウ", "u"], ["え", "エ", "e"], ["お", "オ", "o"],
  ["か", "カ", "ka"], ["き", "キ", "ki"], ["く", "ク", "ku"], ["け", "ケ", "ke"], ["こ", "コ", "ko"],
  ["さ", "サ", "sa"], ["し", "シ", "shi", "si"], ["す", "ス", "su"], ["せ", "セ", "se"], ["そ", "ソ", "so"],
  ["た", "タ", "ta"], ["ち", "チ", "chi", "ti"], ["つ", "ツ", "tsu", "tu"], ["て", "テ", "te"], ["と", "ト", "to"],
  ["な", "ナ", "na"], ["に", "ニ", "ni"], ["ぬ", "ヌ", "nu"], ["ね", "ネ", "ne"], ["の", "ノ", "no"],
  ["は", "ハ", "ha"], ["ひ", "ヒ", "hi"], ["ふ", "フ", "fu", "hu"], ["へ", "ヘ", "he"], ["ほ", "ホ", "ho"],
  ["ま", "マ", "ma"], ["み", "ミ", "mi"], ["む", "ム", "mu"], ["め", "メ", "me"], ["も", "モ", "mo"],
  ["や", "ヤ", "ya"], ["ゆ", "ユ", "yu"], ["よ", "ヨ", "yo"],
  ["ら", "ラ", "ra"], ["り", "リ", "ri"], ["る", "ル", "ru"], ["れ", "レ", "re"], ["ろ", "ロ", "ro"],
  ["わ", "ワ", "wa"], ["を", "ヲ", "wo", "o"],
  ["ん", "ン", "n", "nn"],
]

const DAKUTEN: Row[] = [
  ["が", "ガ", "ga"], ["ぎ", "ギ", "gi"], ["ぐ", "グ", "gu"], ["げ", "ゲ", "ge"], ["ご", "ゴ", "go"],
  ["ざ", "ザ", "za"], ["じ", "ジ", "ji", "zi"], ["ず", "ズ", "zu"], ["ぜ", "ゼ", "ze"], ["ぞ", "ゾ", "zo"],
  ["だ", "ダ", "da"], ["ぢ", "ヂ", "ji", "di"], ["づ", "ヅ", "zu", "du"], ["で", "デ", "de"], ["ど", "ド", "do"],
  ["ば", "バ", "ba"], ["び", "ビ", "bi"], ["ぶ", "ブ", "bu"], ["べ", "ベ", "be"], ["ぼ", "ボ", "bo"],
  ["ぱ", "パ", "pa"], ["ぴ", "ピ", "pi"], ["ぷ", "プ", "pu"], ["ぺ", "ペ", "pe"], ["ぽ", "ポ", "po"],
]

const COMBINATION: Row[] = [
  ["きゃ", "キャ", "kya"], ["きゅ", "キュ", "kyu"], ["きょ", "キョ", "kyo"],
  ["しゃ", "シャ", "sha", "sya"], ["しゅ", "シュ", "shu", "syu"], ["しょ", "ショ", "sho", "syo"],
  ["ちゃ", "チャ", "cha", "tya", "cya"], ["ちゅ", "チュ", "chu", "tyu", "cyu"], ["ちょ", "チョ", "cho", "tyo", "cyo"],
  ["にゃ", "ニャ", "nya"], ["にゅ", "ニュ", "nyu"], ["にょ", "ニョ", "nyo"],
  ["ひゃ", "ヒャ", "hya"], ["ひゅ", "ヒュ", "hyu"], ["ひょ", "ヒョ", "hyo"],
  ["みゃ", "ミャ", "mya"], ["みゅ", "ミュ", "myu"], ["みょ", "ミョ", "myo"],
  ["りゃ", "リャ", "rya"], ["りゅ", "リュ", "ryu"], ["りょ", "リョ", "ryo"],
  ["ぎゃ", "ギャ", "gya"], ["ぎゅ", "ギュ", "gyu"], ["ぎょ", "ギョ", "gyo"],
  ["じゃ", "ジャ", "ja", "jya", "zya"], ["じゅ", "ジュ", "ju", "jyu", "zyu"], ["じょ", "ジョ", "jo", "jyo", "zyo"],
  ["びゃ", "ビャ", "bya"], ["びゅ", "ビュ", "byu"], ["びょ", "ビョ", "byo"],
  ["ぴゃ", "ピャ", "pya"], ["ぴゅ", "ピュ", "pyu"], ["ぴょ", "ピョ", "pyo"],
]

function build(script: KanaScript): Kana[] {
  const fromRows = (rows: Row[], group: KanaGroup): Kana[] =>
    rows.map(([hiragana, katakana, ...romaji]) => ({
      char: script === "hiragana" ? hiragana : katakana,
      group,
      romaji,
    }))

  return [
    ...fromRows(MAIN, "main"),
    ...fromRows(DAKUTEN, "dakuten"),
    ...fromRows(COMBINATION, "combination"),
  ]
}

export const KANA: Record<KanaScript, Kana[]> = {
  hiragana: build("hiragana"),
  katakana: build("katakana"),
}

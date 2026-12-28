import { View, div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { agents, spaces, shared, theme, layouts, run } from "herdr";

// Only an operator should edit these names after reviewing the referenced layouts and mods.
// This display filter is not an access control. Herdr itself can show other layouts.
const approved = ["main", "terminals", "planeo", "win98"];
const titles = { planeo: "Planeo activity", main: "Herdr", terminals: "Terminals", win98: "Herdr 98" };

export default class PlaneoViews extends View {
  render() {
    const t = theme();
    const here = shared("layout") || "main";
    const installed = layouts();
    const all = spaces();
    const list = agents();
    const waiting = list.filter(a => a.status === "blocked").length;
    const label = text => div().text_size(11).text_color(t.muted).child(text);
    const item = (id, text, sub, fn, active = false) => h_flex().id(id).h(40).px(14)
      .gap(10).rounded(8).items_center().bg(active ? "#195548" : t.chrome)
      .text_color(active ? "#ffffff" : t.foreground)
      .cursor_pointer().on_click(fn)
      .child(div().size(7).rounded(4).bg(active ? "#b6f4c9" : t.muted))
      .child(text).child(div().flex_1())
      .child(div().text_size(11).text_color(active ? "#d2f5de" : t.muted).child(sub));
    const view = v_flex().size_full().p(18).gap(10).bg(t.background).text_color(t.foreground).text_size(13)
      .child(v_flex().p(16).gap(7).rounded(11).bg("#163e35").text_color("#ffffff")
        .child(div().text_size(18).child("Planeo   /   Crew desk"))
        .child(div().text_size(12).text_color("#cde8d6").child(all.length + " spaces     " + list.length + " reporting agents     " + waiting + " need you")))
      .child(label("WORKSPACES"));
    for (const space of all.slice(0, 4)) {
      const tab = space.tabs.find(t => t.active);
      view.child(item("space-" + space.id, space.name.slice(0, 36), space.status || tab?.name.slice(0, 32) || "Open",
        () => run("space.select", {id: space.id}), space.active));
    }
    if (all.length > 4) view.child(label("Showing the first four spaces. Open the sidebar for the rest."));
    view.child(label("LAYOUTS   /   " + here));
    for (const name of approved) {
      if (installed.includes(name)) view.child(item("layout-" + name, titles[name] || name, here === name ? "Selected" : "Switch",
        () => run("layout.switch", {name}), here === name));
    }
    return view.child(label("PLANEO INTELLIGENCE"))
      .child(item("diagrams","Archify evidence","Diagrams", (_, cx) => cx.open_url("http://127.0.0.1:43971/#architecture")))
      .child(item("interview","Choose a layout","Interview", (_, cx) => cx.open_url("http://127.0.0.1:43971/#layouts")))
      .child(label("Start the local review server before opening links."));
  }
}

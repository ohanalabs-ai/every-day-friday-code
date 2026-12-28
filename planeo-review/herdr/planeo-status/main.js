import { View, div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, spaces, run } from "herdr";

// Decorative movement is opt-in. The only inputs are foreground space and agent states.
export default class PlaneoStatus extends View {
  init(props, cx) {
    this.tick = 0;
    this.motion = false;
    cx.timer.every(160, cx => {
      if (!this.motion) return;
      this.tick = (this.tick + 1) % 120;
      cx.notify();
    });
  }
  render() {
    const space = spaces().find(s => s.active);
    const reporting = agents().filter(a => a.space === space?.id);
    const count = key => reporting.filter(a => a.status === key).length;
    const busy = count("working");
    const hold = count("blocked") + count("error");
    const bar = h_flex().size_full().items_center().px(16).gap(14).rounded(9)
      .bg("#123d35").text_color("#f2fffa").text_size(13)
      .child(div().text_color("#b7f4c6").child("PLANEO"))
      .child(space?.name.slice(0,38) || "No active workspace")
      .child(div().flex_1());
    for (const agent of reporting.slice(0,8)) {
      const color = ({working:"#9cdbf7",blocked:"#ffbb71",done:"#a7f7bf",error:"#fe8891"})[agent.status] || "#a8bab4";
      const chip = h_flex().gap(3).items_center().id("report-"+agent.address).cursor_pointer()
        .on_click(() => run("agent.focus", {terminal:agent.address}));
      for (let j = 0; j < 7; j++) {
        const phase = this.motion && agent.status === "working" ? this.tick : 0;
        const h = agent.status === "idle" ? 5 : 5 + Math.round(18 * (0.5+0.5*Math.sin(j*1.1+phase*Math.PI/6)));
        chip.child(div().w(4).h(h).rounded(2).bg(color));
      }
      bar.child(chip);
    }
    return bar.child(div().flex_1()).child(busy + " working")
      .child(div().text_color(hold ? "#ffcb86" : "#b7f4c6").child(hold + " need you"))
      .child(div().id("motion").rounded(7).bg("#24564c").px(12).py(6).cursor_pointer()
        .on_click((_,cx) => {this.motion = !this.motion;cx.notify();})
        .child(this.motion ? "Pause motion" : "Enable motion"))
      .child(div().id("workspace").cursor_pointer().on_click(()=>run("layout.switch",{name:"main"})).child("Exit layout"));
  }
}

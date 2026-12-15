package id.ardan.pembersihdatacsv;
import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.os.Bundle;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class MainActivity extends Activity {
    Ui ui;EditText input;LinearLayout result;String cleaned="";
    protected void onCreate(Bundle b){super.onCreate(b);ui=new Ui(this,Color.rgb(15,118,110));
      getWindow().setStatusBarColor(ui.bg);getWindow().setNavigationBarColor(ui.bg);
      LinearLayout c=ui.column();ui.header(c,"CSV","Pembersih CSV","Rapikan data sebelum diolah");
      LinearLayout card=ui.card();card.addView(ui.label("Data CSV"));
      input=ui.multiline("nama, kota\nArdan, Pare\nArdan, Pare\n\nBudi, Kediri",8);ui.add(card,input,10);
      Button pick=ui.textButton("Pilih berkas CSV");pick.setOnClickListener(v->pick());ui.add(card,pick,4);ui.add(c,card);
      Button go=ui.primary("Bersihkan data");go.setOnClickListener(v->clean());ui.add(c,go,16);
      result=ui.column();ui.add(c,result,20);setContentView(ui.screen(c,null));}
    void pick(){Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("*/*");startActivityForResult(i,1);}
    protected void onActivityResult(int req,int res,Intent data){super.onActivityResult(req,res,data);
      if(res!=RESULT_OK||data==null||data.getData()==null)return;
      if(req==1){try(InputStream in=getContentResolver().openInputStream(data.getData());
          ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[8192];int n;
          while((n=in.read(buf))>0)out.write(buf,0,n);input.setText(new String(out.toByteArray(),StandardCharsets.UTF_8));}
        catch(Exception e){ui.toast("Berkas tidak bisa dibaca");}}
      if(req==2){try(OutputStream out=getContentResolver().openOutputStream(data.getData())){
          out.write(cleaned.getBytes(StandardCharsets.UTF_8));ui.toast("CSV bersih tersimpan");}
        catch(Exception e){ui.toast("Gagal menyimpan CSV");}}}
    void clean(){result.removeAllViews();String raw=input.getText().toString();
      if(raw.trim().isEmpty()){result.addView(ui.text("Isi data CSV dulu.",14,ui.danger,false));return;}
      String first=raw.split("\n")[0];char delim=first.chars().filter(ch->ch==';').count()>first.chars().filter(ch->ch==',').count()?';':',';
      LinkedHashSet<String> seen=new LinkedHashSet<>();List<String> out=new ArrayList<>();int removed=0;
      for(String line:raw.split("\r?\n")){String[] cells=line.split(java.util.regex.Pattern.quote(String.valueOf(delim)),-1);
        List<String> cleanCells=new ArrayList<>();boolean allEmpty=true;
        for(String cell:cells){String v=cell.trim().replaceAll("\\s+"," ");cleanCells.add(v);if(!v.isEmpty())allEmpty=false;}
        if(allEmpty){removed++;continue;}
        String joined=String.join(String.valueOf(delim),cleanCells);
        if(!seen.add(joined)){removed++;continue;}out.add(joined);}
      cleaned=String.join("\n",out);
      ui.summary(result,"Baris bersih",out.size()+"",removed+" baris kosong/duplikat dibuang · pemisah '"+delim+"'");
      ui.section(result,"Pratinjau","Bagikan",v->share());
      LinearLayout card=ui.card();TextView t=ui.text(cleaned,13,ui.ink,false);t.setTypeface(android.graphics.Typeface.MONOSPACE);
      card.addView(t);ui.add(result,card);
      Button save=ui.primary("Simpan CSV bersih");save.setOnClickListener(v->save());ui.add(result,save,14);}
    void share(){Intent i=new Intent(Intent.ACTION_SEND);i.setType("text/plain");i.putExtra(Intent.EXTRA_TEXT,cleaned);
      startActivity(Intent.createChooser(i,"Bagikan CSV bersih"));}
    void save(){Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);
      i.setType("text/csv");i.putExtra(Intent.EXTRA_TITLE,"data-bersih.csv");startActivityForResult(i,2);}
}
